from __future__ import annotations

import math
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import pytest

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "super-osgood-blowup-concentration.md"
)
HIERARCHY_DEPTHS = (1, 2, 3, 4, 5)


def _iterated_log_factors(value: float, depth: int) -> tuple[float, ...]:
    current = 1.0 + max(math.log(value), 0.0)
    factors = [current]
    for _ in range(1, depth):
        current = 1.0 + math.log(current)
        factors.append(current)
    return tuple(factors)


def _product(values: tuple[Fraction, ...]) -> Fraction:
    result = Fraction(1)
    for value in values:
        result *= value
    return result


def _discrete_layer_cake_moment(
    values: tuple[Fraction, ...],
    weights: tuple[Fraction, ...],
    power: int,
) -> Fraction:
    boundaries = (Fraction(0), *sorted(set(values)))
    result = Fraction(0)
    for lower, upper in pairwise(boundaries):
        tail_measure = sum(
            (weight for value, weight in zip(values, weights, strict=True) if value >= upper),
            start=Fraction(0),
        )
        result += tail_measure * (upper**power - lower**power)
    return result


@pytest.mark.parametrize("depth", HIERARCHY_DEPTHS)
def test_iterated_log_controls_are_positive_and_nondecreasing(depth: int) -> None:
    inputs = (0.25, 1.0, math.e, math.exp(math.e), math.exp(math.exp(math.e)))
    controls = tuple(math.prod(_iterated_log_factors(value, depth)) for value in inputs)

    assert all(control >= 1.0 for control in controls)
    assert all(left <= right for left, right in pairwise(controls))


@pytest.mark.parametrize(
    "levels",
    (
        (Fraction(2),),
        (Fraction(2), Fraction(3)),
        (Fraction(2), Fraction(3), Fraction(5)),
        (Fraction(2), Fraction(3), Fraction(5), Fraction(7)),
    ),
)
def test_log_of_last_iterate_has_exact_osgood_integrand(
    levels: tuple[Fraction, ...],
) -> None:
    independent_variable = Fraction(11, 3)
    last_iterate_derivative = 1 / independent_variable
    for previous_level in levels[:-1]:
        last_iterate_derivative /= previous_level
    log_last_iterate_derivative = last_iterate_derivative / levels[-1]

    assert log_last_iterate_derivative == 1 / (
        independent_variable * _product(levels)
    )


def test_multiplying_an_osgood_control_only_rescales_its_primitive() -> None:
    base_truncated_integral = Fraction(17, 5)
    multiplier = Fraction(13, 7)

    scaled_truncated_integral = base_truncated_integral / multiplier

    assert multiplier * scaled_truncated_integral == base_truncated_integral
    assert scaled_truncated_integral > 0


def test_osgood_barrier_contact_has_vanishing_cubic_saturation_scale() -> None:
    viscosity = Fraction(2)
    growth_constant = Fraction(3)
    side_length = Fraction(5)
    barrier_values = (
        (Fraction(10), Fraction(4)),
        (Fraction(100), Fraction(8)),
        (Fraction(1000), Fraction(16)),
    )
    saturations = tuple(
        viscosity**2 * barrier / (growth_constant * side_length * enstrophy)
        for enstrophy, barrier in barrier_values
    )

    assert saturations == (Fraction(8, 75), Fraction(8, 375), Fraction(16, 3750))
    assert all(left > right for left, right in pairwise(saturations))


def test_relative_ray_saturation_has_exact_squared_deficit() -> None:
    ray_ratios = (Fraction(4, 5), Fraction(1), Fraction(2), Fraction(5))

    for ray_ratio in ray_ratios:
        relative_saturation = (4 * ray_ratio - 3) / ray_ratio**4
        deficit = (
            (ray_ratio - 1) ** 2
            * (ray_ratio**2 + 2 * ray_ratio + 3)
            / ray_ratio**4
        )

        assert relative_saturation > 0
        assert 1 - relative_saturation == deficit

    assert (4 * Fraction(3, 4) - 3) / Fraction(3, 4) ** 4 == 0


def test_bounded_defect_forces_an_exact_normalized_scale_lower_bound() -> None:
    side_length = Fraction(2)
    viscosity = Fraction(3)
    enstrophy = Fraction(8)
    efficiency = Fraction(90)
    leading_constant = Fraction(5)
    bounded_defect = Fraction(7)
    amplitude = Fraction(4)
    normalized_dissipation = Fraction(16)
    normalized_stretching = (
        efficiency * amplitude / (4 * side_length * viscosity)
        + viscosity * normalized_dissipation / amplitude
    )
    contact_excess = (
        efficiency * amplitude / (4 * side_length * viscosity) - bounded_defect
    )
    lower_bound_base = contact_excess / leading_constant

    assert amplitude**2 == 2 * enstrophy
    assert normalized_stretching - viscosity * normalized_dissipation / amplitude == (
        efficiency * amplitude / (4 * side_length * viscosity)
    )
    assert contact_excess > 0
    assert (normalized_stretching - bounded_defect) ** 4 <= (
        leading_constant**4 * normalized_dissipation**3
    )
    assert normalized_dissipation**3 >= lower_bound_base**4


def test_cube_dilation_preserves_cubic_ratio_energy_product_and_efficiency() -> None:
    side_length = Fraction(7, 3)
    viscosity = Fraction(5, 11)
    kinetic_energy = Fraction(13, 5)
    enstrophy = Fraction(17, 7)
    enstrophy_derivative = Fraction(19, 13)
    unit_kinetic_energy = kinetic_energy / side_length
    unit_enstrophy = side_length * enstrophy
    unit_enstrophy_derivative = side_length**3 * enstrophy_derivative
    unit_efficiency = viscosity * unit_enstrophy_derivative / unit_enstrophy**2
    side_efficiency = (
        side_length * viscosity * enstrophy_derivative / enstrophy**2
    )
    equation_term_scales = (
        side_length * side_length**2,
        side_length * side_length * side_length,
        side_length * side_length**2,
        side_length**2 * side_length,
    )

    assert all(term_scale == side_length**3 for term_scale in equation_term_scales)
    assert unit_enstrophy_derivative / unit_enstrophy**3 == (
        enstrophy_derivative / enstrophy**3
    )
    assert unit_enstrophy * unit_kinetic_energy == enstrophy * kinetic_energy
    assert unit_efficiency == side_efficiency


def test_cubic_growth_converts_exactly_to_the_ordinary_time_budget() -> None:
    growth_constant = Fraction(3, 5)
    side_length = Fraction(7, 2)
    viscosity = Fraction(2, 3)
    enstrophy = Fraction(11, 4)
    initial_kinetic_energy = Fraction(19, 3)
    terminal_kinetic_energy = Fraction(5, 6)

    efficiency_upper = growth_constant * side_length * enstrophy / viscosity**2
    dissipation_density = 2 * viscosity * enstrophy
    energy_loss = initial_kinetic_energy - terminal_kinetic_energy
    integrated_upper = growth_constant * side_length * energy_loss / (2 * viscosity**3)
    maximal_budget = (
        growth_constant * side_length * initial_kinetic_energy / (2 * viscosity**3)
    )
    reciprocal_budget = side_length * viscosity / enstrophy

    assert efficiency_upper == (
        growth_constant * side_length * dissipation_density / (2 * viscosity**3)
    )
    assert integrated_upper <= maximal_budget
    assert reciprocal_budget <= maximal_budget
    assert enstrophy * initial_kinetic_energy >= 2 * viscosity**4 / growth_constant


def test_strict_small_data_condition_gives_exact_positive_reciprocal_bound() -> None:
    growth_constant = Fraction(1)
    viscosity = Fraction(2)
    initial_enstrophy = Fraction(1)
    initial_kinetic_energy = Fraction(4)
    equality_kinetic_energy = 2 * viscosity**4 / (
        growth_constant * initial_enstrophy
    )
    reciprocal_lower = (
        1 / initial_enstrophy
        - growth_constant * initial_kinetic_energy / (2 * viscosity**4)
    )
    enstrophy_upper = initial_enstrophy / (
        1
        - growth_constant
        * initial_enstrophy
        * initial_kinetic_energy
        / (2 * viscosity**4)
    )

    assert initial_enstrophy * initial_kinetic_energy < 2 * viscosity**4 / growth_constant
    assert reciprocal_lower == Fraction(7, 8)
    assert enstrophy_upper == 1 / reciprocal_lower == Fraction(8, 7)
    assert (
        1 / initial_enstrophy
        - growth_constant * equality_kinetic_energy / (2 * viscosity**4)
        == 0
    )


@pytest.mark.parametrize("power", (1, 2, 3, 4))
def test_layer_cake_identity_is_exact_for_finite_dissipation_measures(power: int) -> None:
    values = (Fraction(1), Fraction(3), Fraction(5))
    weights = (Fraction(1, 7), Fraction(2, 7), Fraction(4, 7))
    direct_moment = sum(
        (weight * value**power for value, weight in zip(values, weights, strict=True)),
        start=Fraction(0),
    )

    assert _discrete_layer_cake_moment(values, weights, power) == direct_moment


def test_proof_records_exact_claims_quantifiers_and_truth_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "limsup_(t -> T-) A_+(t)/g(E(t)) = +infinity",
        "positive, continuous, and nondecreasing",
        "If E ever vanished",
        "h(r) = M g(r)",
        "L_1(x) = 1+log_+(x)",
        "L_(j+1)(x) = 1+log L_j(x)",
        "g_m(x) = product_(j=1)^m L_j(x)",
        "integral_1^R dx/[x g_m(x)] = log L_m(R)",
        "A_+(t) > C g_m(E(t)/E0)",
        "theta(t) = nu^3 E'(t)/[gamma E(t)^3]",
        "theta(t) = [nu^2/(gamma L)] A(t)/E(t)",
        "g(r)/r -> 0",
        "theta = [C nu^2/(gamma L)] g(E)/E -> 0",
        "theta(c v)/Theta(v) = (4x-3)/x^4",
        "(x-1)^2(x^2+2x+3)/x^4",
        "cannot by itself prove an Osgood barrier",
        "A c/(4Lnu) = s-nu d/c",
        "d >= [(A sqrt(2E)/(4Lnu)-b)/a]^(4/3)",
        "D(v(t)) -> infinity",
        "simultaneously have vanishing cubic saturation and ultraviolet normalized scale",
        "although their saturation need not vanish",
        "v(y,s) = L u(Ly,L^2 s)",
        "K_v(s) = K_u(t)/L",
        "E_v(s) = L E_u(t)",
        "dE_v/ds = L^3 dE_u/dt",
        "nu_v = nu_u = nu",
        "gamma is unchanged",
        "E_v(s) K_v(s) = E_u(t) K_u(t)",
        "does not independently prove that estimate",
        "integral_0^T A_+(t) dt <= gamma L K0/(2 nu^3)",
        "27 L K0/(16 pi^4 nu^3)",
        "E0 K0 < 2 nu^4/gamma",
        "E(t) <= E0/[1-gamma E0 K0/(2 nu^4)]",
        "finite maximal time is impossible",
        "E0 K0 < 16 pi^4 nu^4/27",
        "This argument does not establish the equality case",
        "d mu(t) = 2 nu E(t) dt = -dK(t)",
        "A_+ not in L^p(d mu)",
        "p integral_Lambda^infinity lambda^(p-1) H_mu(lambda) d lambda = +infinity",
        "E0 K0 >= 2 nu^4/gamma",
        "16 pi^4 nu^4/27",
        "does not prove that finite-time blowup occurs",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
