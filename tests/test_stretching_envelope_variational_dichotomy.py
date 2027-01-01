from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "stretching-envelope-variational-dichotomy.md"
)

type Exponent = tuple[int, int, int]
type Mode = tuple[int, int, int]
type Polynomial = dict[Exponent, Fraction]
type PolynomialVector = tuple[Polynomial, Polynomial, Polynomial]

COORDINATE_EXPONENTS: tuple[Exponent, ...] = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def _polynomial_add(*values: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for value in values:
        for exponent, coefficient in value.items():
            result[exponent] = result.get(exponent, Fraction(0)) + coefficient
    return {exponent: coefficient for exponent, coefficient in result.items() if coefficient}


def _polynomial_scale(value: Polynomial, factor: Fraction | int) -> Polynomial:
    return {exponent: Fraction(factor) * coefficient for exponent, coefficient in value.items()}


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_exponent, left_coefficient in left.items():
        for right_exponent, right_coefficient in right.items():
            exponent = (
                left_exponent[0] + right_exponent[0],
                left_exponent[1] + right_exponent[1],
                left_exponent[2] + right_exponent[2],
            )
            result[exponent] = result.get(exponent, Fraction(0)) + (
                left_coefficient * right_coefficient
            )
    return {exponent: coefficient for exponent, coefficient in result.items() if coefficient}


def _gaussian_derivative(value: Polynomial, axis: int) -> Polynomial:
    polynomial_derivative: Polynomial = {}
    for exponent, coefficient in value.items():
        if exponent[axis] == 0:
            continue
        next_exponent = list(exponent)
        next_exponent[axis] -= 1
        derived_exponent = next_exponent[0], next_exponent[1], next_exponent[2]
        polynomial_derivative[derived_exponent] = coefficient * exponent[axis]
    gaussian_derivative = _polynomial_multiply(
        value,
        {COORDINATE_EXPONENTS[axis]: Fraction(-2)},
    )
    return _polynomial_add(polynomial_derivative, gaussian_derivative)


def _curl(value: PolynomialVector) -> PolynomialVector:
    return (
        _polynomial_add(
            _gaussian_derivative(value[2], 1),
            _polynomial_scale(_gaussian_derivative(value[1], 2), -1),
        ),
        _polynomial_add(
            _gaussian_derivative(value[0], 2),
            _polynomial_scale(_gaussian_derivative(value[2], 0), -1),
        ),
        _polynomial_add(
            _gaussian_derivative(value[1], 0),
            _polynomial_scale(_gaussian_derivative(value[0], 1), -1),
        ),
    )


def _odd_double_factorial(value: int) -> int:
    result = 1
    for factor in range(1, value + 1, 2):
        result *= factor
    return result


def _normalized_weight_three_moment(exponent: Exponent) -> Fraction:
    result = Fraction(1)
    for power in exponent:
        if power % 2:
            return Fraction(0)
        half_power = power // 2
        result *= Fraction(
            _odd_double_factorial(power - 1),
            2**half_power * 3**half_power,
        )
    return result


def _stretching_gaussian_coefficient(vector_potential: PolynomialVector) -> Fraction:
    velocity = _curl(vector_potential)
    vorticity = _curl(velocity)
    integrand: Polynomial = {}
    for first in range(3):
        for second in range(3):
            term = _polynomial_multiply(
                _polynomial_multiply(vorticity[first], vorticity[second]),
                _gaussian_derivative(velocity[first], second),
            )
            integrand = _polynomial_add(integrand, term)
    return sum(
        (
            coefficient * _normalized_weight_three_moment(exponent)
            for exponent, coefficient in integrand.items()
        ),
        start=Fraction(0),
    )


def _add_modes(first: Mode, second: Mode, third: Mode) -> Mode:
    return (
        first[0] + second[0] + third[0],
        first[1] + second[1] + third[1],
        first[2] + second[2] + third[2],
    )


def test_direct_method_interpolation_exponent_closes_the_cubic() -> None:
    interpolation_weight = Fraction(1, 2)
    reciprocal_l3 = interpolation_weight / 2 + (1 - interpolation_weight) / 6

    assert reciprocal_l3 == Fraction(1, 3)
    assert 3 * reciprocal_l3 == 1


def test_first_shell_has_no_closed_nonzero_cubic_triple() -> None:
    positive_modes: tuple[Mode, ...] = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    first_shell = tuple(
        (*positive_modes, *((-mode[0], -mode[1], -mode[2]) for mode in positive_modes))
    )
    closed_triples = tuple(
        (first, second, third)
        for first in first_shell
        for second in first_shell
        for third in first_shell
        if _add_modes(first, second, third) == (0, 0, 0)
    )

    assert closed_triples == ()


def test_canonical_family_is_positive_arbitrarily_above_the_poincare_floor() -> None:
    face_amplitude = Fraction(1, 100)
    axial_amplitude_squared = Fraction(1, 6) - 4 * face_amplitude**2
    enstrophy = 3 * axial_amplitude_squared + 12 * face_amplitude**2
    dissipation = 6 * axial_amplitude_squared + 48 * face_amplitude**2
    stretching_without_volume_factor = 12 * axial_amplitude_squared * face_amplitude

    assert enstrophy == Fraction(1, 2)
    assert dissipation == 1 + 24 * face_amplitude**2
    assert stretching_without_volume_factor > 0


def test_explicit_gaussian_vector_potential_has_positive_stretching() -> None:
    vector_potential: PolynomialVector = (
        {},
        {(3, 0, 2): Fraction(-1)},
        {(3, 3, 2): Fraction(-1)},
    )

    assert _stretching_gaussian_coefficient(vector_potential) == Fraction(185, 7776)


def test_localized_bubble_exponents_force_constraint_saturation() -> None:
    coefficient_exponent = Fraction(-5, 4)
    h2_perturbation_exponent = coefficient_exponent + 1
    quadratic_error_exponent = 2 * coefficient_exponent
    positive_cubic_exponent = 3 * coefficient_exponent + Fraction(3, 2)

    assert h2_perturbation_exponent == Fraction(-1, 4)
    assert quadratic_error_exponent == Fraction(-5, 2)
    assert positive_cubic_exponent == Fraction(-9, 4)
    assert positive_cubic_exponent > quadratic_error_exponent


def test_kkt_and_full_theta_multipliers_have_exact_conventions() -> None:
    stretching = Fraction(7)
    dissipation = Fraction(11)
    theta_dissipation_multiplier = 3 * stretching / (4 * dissipation)
    theta_enstrophy_multiplier = 3 * stretching - 2 * theta_dissipation_multiplier * dissipation
    amplitude_kkt_value = (
        theta_enstrophy_multiplier + 2 * theta_dissipation_multiplier * dissipation
    )

    assert theta_dissipation_multiplier == Fraction(21, 44)
    assert theta_enstrophy_multiplier == 3 * stretching / 2
    assert amplitude_kkt_value == 3 * stretching


def test_scalar_envelope_derivative_matches_full_theta_multiplier() -> None:
    stretching_envelope = Fraction(7)
    dissipation = Fraction(11)
    envelope_derivative = 3 * stretching_envelope / (4 * dissipation)
    logarithmic_theta_derivative = 4 * envelope_derivative / stretching_envelope - 3 / dissipation

    assert logarithmic_theta_derivative == 0


def test_phi_comparison_has_correct_one_sided_multiplier_orientation() -> None:
    central_dissipation = Fraction(16)
    central_stretching = Fraction(8)
    target_multiplier = 3 * central_stretching / (4 * central_dissipation)

    left_dissipation = Fraction(1)
    left_stretching_bound = Fraction(1)
    left_secant = (left_stretching_bound - central_stretching) / (
        left_dissipation - central_dissipation
    )

    right_dissipation = Fraction(81)
    right_stretching_bound = Fraction(27)
    right_secant = (right_stretching_bound - central_stretching) / (
        right_dissipation - central_dissipation
    )

    assert central_stretching**4 / central_dissipation**3 == 1
    assert left_stretching_bound**4 / left_dissipation**3 == 1
    assert right_stretching_bound**4 / right_dissipation**3 == 1
    assert left_secant >= target_multiplier
    assert right_secant <= target_multiplier


def test_global_envelope_comparison_controls_both_stretching_signs() -> None:
    envelope_stretching = Fraction(4)
    maximizing_dissipation = Fraction(8)
    candidate_stretching = Fraction(-3)
    candidate_dissipation = Fraction(9)

    envelope_ratio = envelope_stretching**4 / maximizing_dissipation**3
    candidate_ratio = candidate_stretching**4 / candidate_dissipation**3

    assert (-candidate_stretching) ** 4 == candidate_stretching**4
    assert candidate_ratio < envelope_ratio


def test_proof_records_theorem_dichotomy_and_nonclaims() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "M(D_0) = max",
        "D_0 < kappa_0^2",
        "D_0 = kappa_0^2",
        "D_0 > kappa_0^2",
        "weakly in H2",
        "strongly in H1",
        "strongly in L3",
        "S(v_*) = M(D_0) > 0",
        "D(v_*) = D_0",
        "185/7776 (pi/3)^(3/2)",
        "1 < p < 3/2",
        "DS(v_*)[h] = alpha De(v_*)[h] + mu DD(v_*)[h]",
        "mu >= 0",
        "alpha = 3S - 2mu D_0",
        "mu = 3S/(4D_0)",
        "Phi(d) = M(d)^4/d^3",
        "Phi(kappa_0^2)=0",
        "mu = M'(d)",
        "finite local maximum of `Phi`",
        "every maximizer `v` at cap `d` is an `H2`-local maximum",
        "does not assume that `M` or `Phi` is differentiable",
        "mu = 3M(d)/(4d)",
        "finite global maximum of `Phi`",
        "a global maximizer of `Theta`",
        "Every maximizing sequence of caps `d_j`",
        "then satisfies `d_j->infinity`",
        "not spatial concentration",
        "actual-absent `DS=0`",
        (
            "deciding neither which branch occurs nor the unconditional existence or "
            "nonexistence of positive full stationary shapes"
        ),
        "does not prove an `R3` rigidity theorem",
        "does not prove an Osgood estimate",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
    assert "every constrained maximizer is full stationary" not in proof
    assert "a full stationary shape exists" not in proof
    assert "a local extremum of `Phi` only brackets the target" not in proof
    assert "nonsmooth or ultraviolet concentration regime" not in proof
