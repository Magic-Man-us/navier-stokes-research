from __future__ import annotations

import itertools
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "bandwidth-one-multiplier-ansatz-obstruction.md"
)
POLARIZATIONS = 2
EXPECTED_TARGET_COEFFICIENT = Fraction(4)

type Mode = tuple[int, int, int]
type Vector = tuple[int, int, int]
type Variable = tuple[Mode, int]
type Monomial = tuple[int, ...]
type IntegerPolynomial = dict[Monomial, int]
type RationalPolynomial = dict[Monomial, Fraction]


def _is_canonical_representative(mode: Mode) -> bool:
    return next(component for component in mode if component != 0) > 0


def _representative_cube_support(bandwidth: int) -> tuple[Mode, ...]:
    modes = (
        (first, second, third)
        for first in range(-bandwidth, bandwidth + 1)
        for second in range(-bandwidth, bandwidth + 1)
        for third in range(-bandwidth, bandwidth + 1)
        if (first, second, third) != (0, 0, 0)
    )
    return tuple(mode for mode in modes if _is_canonical_representative(mode))


def _negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _dot(left: Vector, right: Vector) -> int:
    return sum(
        left_component * right_component
        for left_component, right_component in zip(left, right, strict=True)
    )


def _cross(left: Vector, right: Vector) -> Vector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _canonical_mode(mode: Mode) -> Mode:
    return mode if _is_canonical_representative(mode) else _negate(mode)


def _transverse_basis(mode: Mode) -> tuple[Vector, Vector]:
    representative = _canonical_mode(mode)
    reference = (0, 1, 0) if representative[1:] == (0, 0) else (1, 0, 0)
    first = _cross(reference, representative)
    second = _cross(representative, first)
    assert _dot(representative, first) == 0
    assert _dot(representative, second) == 0
    assert _dot(first, second) == 0
    return first, second


def _stripped_trilinear(
    first: Variable,
    second: Variable,
    third: Variable,
    basis: dict[Variable, Vector],
) -> int:
    if _add(_add(first[0], second[0]), third[0]) != (0, 0, 0):
        return 0
    return _dot(first[0], first[0]) * _dot(
        basis[first],
        _cross(basis[second], _cross(third[0], basis[third])),
    )


def _derivative_polynomial(
    variation: Variable,
    variables: tuple[Variable, ...],
    basis: dict[Variable, Vector],
) -> IntegerPolynomial:
    polynomial: IntegerPolynomial = {}
    for left_index in range(len(variables)):
        for right_index in range(left_index, len(variables)):
            ordered_pairs = (
                ((left_index, right_index),)
                if left_index == right_index
                else ((left_index, right_index), (right_index, left_index))
            )
            coefficient = 0
            for ordered_left, ordered_right in ordered_pairs:
                left = variables[ordered_left]
                right = variables[ordered_right]
                coefficient += _stripped_trilinear(variation, left, right, basis)
                coefficient += _stripped_trilinear(left, variation, right, basis)
                coefficient += _stripped_trilinear(left, right, variation, basis)
            if coefficient:
                polynomial[(left_index, right_index)] = coefficient
    return polynomial


def _stretching_polynomial(
    variables: tuple[Variable, ...],
    basis: dict[Variable, Vector],
) -> RationalPolynomial:
    polynomial: defaultdict[Monomial, Fraction] = defaultdict(Fraction)
    for variable_index, variable in enumerate(variables):
        derivative = _derivative_polynomial(variable, variables, basis)
        for monomial, coefficient in derivative.items():
            polynomial[tuple(sorted((variable_index, *monomial)))] += Fraction(coefficient, 3)
    return {monomial: coefficient for monomial, coefficient in polynomial.items() if coefficient}


def _monomial_complement(
    whole: Monomial,
    part: Monomial,
) -> Monomial | None:
    remaining = list(whole)
    for variable_index in part:
        try:
            remaining.remove(variable_index)
        except ValueError:
            return None
    return tuple(remaining)


def _monomial_character(
    monomial: Monomial,
    variables: tuple[Variable, ...],
) -> Mode:
    character = (0, 0, 0)
    for variable_index in monomial:
        character = _add(character, variables[variable_index][0])
    return character


def test_degree_six_multiplier_ansatz_has_exact_unsupported_monomial() -> None:
    active_representatives = _representative_cube_support(1)
    complete_representatives = _representative_cube_support(2)
    active_signed = active_representatives + tuple(map(_negate, active_representatives))
    outer_representatives = tuple(
        mode for mode in complete_representatives if mode not in frozenset(active_representatives)
    )
    outer_signed = outer_representatives + tuple(map(_negate, outer_representatives))
    variables = tuple(
        (mode, polarization) for mode in active_signed for polarization in range(POLARIZATIONS)
    )
    outer_variations = tuple(
        (mode, polarization) for mode in outer_signed for polarization in range(POLARIZATIONS)
    )
    basis = {
        variable: _transverse_basis(variable[0])[variable[1]]
        for variable in (*variables, *outer_variations)
    }
    stretching = _stretching_polynomial(variables, basis)
    witness_variables: tuple[Variable, ...] = (
        ((0, 0, 1), 0),
        ((0, 0, 1), 0),
        ((0, 1, -1), 1),
        ((0, 1, -1), 1),
        ((0, -1, 0), 1),
        ((0, -1, 0), 1),
    )
    witness = tuple(sorted(variables.index(variable) for variable in witness_variables))
    target_coefficient = sum(
        left_coefficient * stretching.get(complement, Fraction(0))
        for left_monomial, left_coefficient in stretching.items()
        if (complement := _monomial_complement(witness, left_monomial)) is not None
    )

    assert target_coefficient == EXPECTED_TARGET_COEFFICIENT

    outer_derivatives_by_character: defaultdict[Mode, list[IntegerPolynomial]] = defaultdict(list)
    for variation in outer_variations:
        outer_derivatives_by_character[variation[0]].append(
            _derivative_polynomial(variation, variables, basis)
        )

    compatible_products = 0
    for multiplier in itertools.combinations_with_replacement(range(len(variables)), 4):
        character = _monomial_character(multiplier, variables)
        for derivative in outer_derivatives_by_character[character]:
            compatible_products += 1
            derivative_monomial = _monomial_complement(witness, multiplier)
            coefficient = (
                0 if derivative_monomial is None else derivative.get(derivative_monomial, 0)
            )
            assert coefficient == 0

    assert compatible_products == 282_280


def test_proof_states_the_exact_scope() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())

    assert "target coefficient is exactly `4`" in proof
    assert "degree-six ideal-membership certificate fails" in proof
    assert "does not prove that a bandwidth-one stationary shape exists or does not exist" in proof
    assert "does not solve the Clay Millennium problem" in proof
