from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "saturation-hessian-tail.md"

type RationalVector = tuple[Fraction, Fraction]
type RayInvariants = tuple[Fraction, Fraction, Fraction]
type FirstVariations = tuple[Fraction, Fraction, Fraction]
type SecondVariations = tuple[Fraction, Fraction, Fraction]
type Mode = tuple[int, int, int]
type Support = frozenset[Mode]


def _add(left: RationalVector, right: RationalVector) -> RationalVector:
    return left[0] + right[0], left[1] + right[1]


def _subtract(left: RationalVector, right: RationalVector) -> RationalVector:
    return left[0] - right[0], left[1] - right[1]


def _scale(value: RationalVector, scalar: Fraction | int) -> RationalVector:
    return Fraction(scalar) * value[0], Fraction(scalar) * value[1]


def _dot(left: RationalVector, right: RationalVector) -> Fraction:
    return left[0] * right[0] + left[1] * right[1]


def _bilinear(left: RationalVector, right: RationalVector) -> RationalVector:
    return (
        left[0] * right[0] + 2 * left[0] * right[1] - left[1] * right[0] + 3 * left[1] * right[1],
        4 * left[0] * right[0]
        - 2 * left[0] * right[1]
        + 5 * left[1] * right[0]
        + left[1] * right[1],
    )


def _nonlinear(value: RationalVector) -> RationalVector:
    return _bilinear(value, value)


def _linearized_nonlinear(
    value: RationalVector,
    direction: RationalVector,
) -> RationalVector:
    return _add(_bilinear(direction, value), _bilinear(value, direction))


def _second_nonlinear(
    left: RationalVector,
    right: RationalVector,
) -> RationalVector:
    return _add(_bilinear(left, right), _bilinear(right, left))


def _stretching(value: RationalVector) -> Fraction:
    return _dot(value, _nonlinear(value))


def _second_stretching_expansion(
    value: RationalVector,
    left: RationalVector,
    right: RationalVector,
) -> Fraction:
    return (
        _dot(left, _linearized_nonlinear(value, right))
        + _dot(right, _linearized_nonlinear(value, left))
        + _dot(value, _second_nonlinear(left, right))
    )


def _log_theta_hessian(
    invariants: RayInvariants,
    first_left: FirstVariations,
    first_right: FirstVariations,
    second: SecondVariations,
) -> Fraction:
    enstrophy, stretching, dissipation = invariants
    de_left, ds_left, dd_left = first_left
    de_right, ds_right, dd_right = first_right
    d2e, d2s, d2d = second
    return (
        4 * (d2s / stretching - ds_left * ds_right / stretching**2)
        - 3 * (d2e / enstrophy - de_left * de_right / enstrophy**2)
        - 3 * (d2d / dissipation - dd_left * dd_right / dissipation**2)
    )


def _minkowski_sum(left: Support, right: Support) -> Support:
    return frozenset(
        (
            first[0] + second[0],
            first[1] + second[1],
            first[2] + second[2],
        )
        for first in left
        for second in right
    )


def _squared_norm(mode: Mode) -> int:
    return sum(component**2 for component in mode)


def _mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_scale(mode: Mode, scalar: int) -> Mode:
    return scalar * mode[0], scalar * mode[1], scalar * mode[2]


def _mode_dot(vector: Mode, mode: Mode) -> int:
    return sum(first * second for first, second in zip(vector, mode, strict=True))


def test_full_log_theta_hessian_has_exact_bilinear_calculus() -> None:
    invariants = (Fraction(7), Fraction(5), Fraction(11))
    first_left = (Fraction(2), Fraction(3), Fraction(5))
    first_right = (Fraction(13), Fraction(17), Fraction(19))
    second = (Fraction(23), Fraction(29), Fraction(31))
    expected = (
        4 * (Fraction(29, 5) - Fraction(51, 25))
        - 3 * (Fraction(23, 7) - Fraction(26, 49))
        - 3 * (Fraction(31, 11) - Fraction(95, 121))
    )

    assert _log_theta_hessian(invariants, first_left, first_right, second) == expected
    assert _log_theta_hessian(invariants, first_right, first_left, second) == expected

    enstrophy, stretching, dissipation = invariants
    radial_first = (2 * enstrophy, 3 * stretching, 2 * dissipation)
    radial_second = (2 * enstrophy, 6 * stretching, 2 * dissipation)
    assert (
        _log_theta_hessian(
            invariants,
            radial_first,
            radial_first,
            radial_second,
        )
        == 0
    )


def test_second_stretching_expansion_matches_exact_mixed_difference() -> None:
    value = (Fraction(2), Fraction(3))
    left = (Fraction(5), Fraction(7))
    right = (Fraction(11), Fraction(13))
    expansion = _second_stretching_expansion(value, left, right)
    mixed_difference = (
        _stretching(_add(_add(value, left), right))
        - _stretching(_subtract(_add(value, left), right))
        - _stretching(_add(_subtract(value, left), right))
        + _stretching(_subtract(_subtract(value, left), right))
    ) / 4

    assert expansion == mixed_difference
    assert _second_stretching_expansion(value, right, left) == expansion


def test_stretching_bound_and_fourier_majorant_constants_are_exact() -> None:
    gradient_operator_bound = Fraction(5, 3)
    vorticity_bound = Fraction(7, 4)
    fourier_majorant = Fraction(2)
    direction_enstrophy_squared = Fraction(13, 5)
    material_bound = gradient_operator_bound + 2 * vorticity_bound
    second_stretching_bound = 2 * material_bound * direction_enstrophy_squared

    assert material_bound == Fraction(31, 6)
    assert material_bound <= 3 * fourier_majorant
    assert second_stretching_bound == Fraction(403, 15)


def test_gradient_support_and_low_tail_endpoints_are_exact() -> None:
    representatives = (
        (1, 0, 0),
        (0, 1, 0),
        (-1, -1, 0),
        (0, 0, 1),
        (-1, 0, -1),
    )
    support = frozenset(
        (*representatives, *((-first, -second, -third) for first, second, third in representatives))
    )
    gradient_support = support | _minkowski_sum(support, support)
    radius_squared = 9
    low_support = frozenset(
        mode for mode in gradient_support if _squared_norm(mode) < radius_squared
    )

    assert gradient_support == support | _minkowski_sum(support, support)
    assert max(_squared_norm(mode) for mode in gradient_support) == 8
    assert low_support == gradient_support
    assert _squared_norm((3, 0, 0)) == radius_squared
    assert not _squared_norm((3, 0, 0)) < radius_squared
    assert _squared_norm((3, 0, 0)) >= radius_squared


def test_tail_constant_is_datum_dependent_and_strictly_improves_with_radius() -> None:
    enstrophy = Fraction(7)
    stretching = Fraction(2)
    dissipation = Fraction(11)
    material_bound = Fraction(3)
    radius_squared = Fraction(25)
    tail_constant = (
        6 * radius_squared / dissipation + 3 / enstrophy - 8 * material_bound / stretching
    )
    next_tail_constant = (
        6 * (radius_squared + 1) / dissipation + 3 / enstrophy - 8 * material_bound / stretching
    )

    assert tail_constant == Fraction(159, 77)
    assert tail_constant > 0
    assert next_tail_constant - tail_constant == Fraction(6, 11)


def test_schur_condition_gives_exact_coercivity_and_requires_a_strict_inequality() -> None:
    low_constant = Fraction(5)
    tail_constant = Fraction(5)
    cross_constant = Fraction(3)
    coercivity = Fraction(2)
    low_norm = Fraction(7, 3)
    tail_norm = Fraction(11, 5)
    positive_form = (
        low_constant * low_norm**2
        - 2 * cross_constant * low_norm * tail_norm
        + tail_constant * tail_norm**2
    )
    coercive_part = coercivity * (low_norm**2 + tail_norm**2)

    assert low_constant * tail_constant > cross_constant**2
    assert (low_constant + tail_constant - 2 * coercivity) ** 2 == (
        (low_constant - tail_constant) ** 2 + 4 * cross_constant**2
    )
    assert positive_form - coercive_part == 3 * (low_norm - tail_norm) ** 2
    assert positive_form >= coercive_part

    boundary_cross_constant = Fraction(5)
    assert low_constant * tail_constant == boundary_cross_constant**2
    assert low_constant - boundary_cross_constant == 0


def test_translation_quotient_uses_only_actual_nonzero_generators() -> None:
    planar_support: tuple[Mode, ...] = (
        (-1, 0, 0),
        (0, -1, 0),
        (0, 1, 0),
        (1, 0, 0),
    )
    translation_tangents = tuple(tuple(mode[axis] for mode in planar_support) for axis in range(3))

    assert translation_tangents[0] != (0, 0, 0, 0)
    assert translation_tangents[1] != (0, 0, 0, 0)
    assert translation_tangents[2] == (0, 0, 0, 0)
    assert (
        sum(
            first * second
            for first, second in zip(
                translation_tangents[0],
                translation_tangents[1],
                strict=True,
            )
        )
        == 0
    )


def test_outermost_double_mode_gives_only_collinear_zero_interactions() -> None:
    outer_mode: Mode = (2, 1, 0)
    other_mode: Mode = (0, 0, 1)
    support: Support = frozenset(
        (
            outer_mode,
            _mode_scale(outer_mode, -1),
            other_mode,
            _mode_scale(other_mode, -1),
        )
    )
    doubled = _mode_scale(outer_mode, 2)
    sum_pairs = frozenset(
        (left, right) for left in support for right in support if _mode_add(left, right) == doubled
    )
    derivative_pairs = frozenset(
        (source, target)
        for source in support
        for target in support
        if _mode_add(doubled, source) == target
    )
    outer_coefficient: Mode = (1, -2, 0)
    doubled_coefficient: Mode = (1, -2, 3)

    assert sum_pairs == frozenset(((outer_mode, outer_mode),))
    assert derivative_pairs == frozenset(((_mode_scale(outer_mode, -1), outer_mode),))
    assert _mode_dot(outer_coefficient, outer_mode) == 0
    assert _mode_dot(outer_coefficient, doubled) == 0
    assert _mode_dot(doubled_coefficient, outer_mode) == 0


def test_proof_records_hessian_tail_result_and_nonclaims() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "D^2 log Theta(v)[h,g]",
        "D^2 S(v)[h,g]",
        "|D^2 S(v)[h,h]| <= 2 M_v ||h||_E^2",
        "M_v <= 3 A_v",
        "Gamma = mathcal S union (mathcal S + mathcal S)",
        "c_rho = 6rho^2/D + 3/e - 8M_v/S",
        "a c_rho > beta^2",
        "mu = [a+c_rho-sqrt((a-c_rho)^2+4beta^2)]/2",
        "amplitude and actual translation generators",
        "finite Morse index",
        "M_v/S",
        "H^2 does not embed into W^{1,infinity}",
        "outermost 2k",
        "does not prove full-space stationarity",
        "does not prove an unconditional regularity theorem",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "uniform quotient coercivity is proved" not in proof
    assert "finite-support extremizer exists" not in proof
