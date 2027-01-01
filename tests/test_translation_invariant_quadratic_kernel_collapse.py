from __future__ import annotations

from fractions import Fraction
from itertools import product
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "translation-invariant-quadratic-kernel-collapse.md"
)

type Coordinate = int
type Axis = int
type Radius = int
type Wavevector = tuple[Coordinate, Coordinate, Coordinate]
type GeneratorCoefficient = int
type MatrixEntry = int
type Matrix3 = tuple[
    tuple[MatrixEntry, MatrixEntry, MatrixEntry],
    tuple[MatrixEntry, MatrixEntry, MatrixEntry],
    tuple[MatrixEntry, MatrixEntry, MatrixEntry],
]


def _translation_generator_commutator(
    left: Wavevector,
    right: Wavevector,
    axis: Axis,
) -> GeneratorCoefficient:
    return left[axis] - right[axis]


def _nonzero_modes(radius: Radius) -> tuple[Wavevector, ...]:
    return tuple(
        (first, second, third)
        for first, second, third in product(range(-radius, radius + 1), repeat=3)
        if (first, second, third) != (0, 0, 0)
    )


def _matrix_entry(left: Matrix3, right: Matrix3, row: Axis, column: Axis) -> MatrixEntry:
    return sum(left[row][inner] * right[inner][column] for inner in range(3))


def _matrix_product(left: Matrix3, right: Matrix3) -> Matrix3:
    return (
        (
            _matrix_entry(left, right, 0, 0),
            _matrix_entry(left, right, 0, 1),
            _matrix_entry(left, right, 0, 2),
        ),
        (
            _matrix_entry(left, right, 1, 0),
            _matrix_entry(left, right, 1, 1),
            _matrix_entry(left, right, 1, 2),
        ),
        (
            _matrix_entry(left, right, 2, 0),
            _matrix_entry(left, right, 2, 1),
            _matrix_entry(left, right, 2, 2),
        ),
    )


def _transpose(matrix: Matrix3) -> Matrix3:
    return (
        (matrix[0][0], matrix[1][0], matrix[2][0]),
        (matrix[0][1], matrix[1][1], matrix[2][1]),
        (matrix[0][2], matrix[1][2], matrix[2][2]),
    )


def _negate(matrix: Matrix3) -> Matrix3:
    return (
        (-matrix[0][0], -matrix[0][1], -matrix[0][2]),
        (-matrix[1][0], -matrix[1][1], -matrix[1][2]),
        (-matrix[2][0], -matrix[2][1], -matrix[2][2]),
    )


def test_translation_generators_forbid_every_distinct_mode_block() -> None:
    modes = _nonzero_modes(2)
    allowed_blocks = 0
    forbidden_blocks = 0
    for left in modes:
        for right in modes:
            commutator_coefficients = tuple(
                _translation_generator_commutator(left, right, axis) for axis in range(3)
            )
            if all(coefficient == 0 for coefficient in commutator_coefficients):
                assert left == right
                allowed_blocks += 1
            else:
                assert left != right
                forbidden_blocks += 1

    assert allowed_blocks == len(modes)
    assert forbidden_blocks == len(modes) * (len(modes) - 1)


def test_positive_rank_one_cross_mode_kernel_still_breaks_translation_symmetry() -> None:
    left = (1, 0, 0)
    right = (0, 1, 0)
    rank_one_kernel = ((1, 1), (1, 1))

    assert rank_one_kernel[0][0] * rank_one_kernel[1][1] - rank_one_kernel[0][1] ** 2 == 0
    assert rank_one_kernel[0][0] > 0
    assert any(_translation_generator_commutator(left, right, axis) != 0 for axis in range(3))


def test_helical_block_positivity_and_reflection_collapse_are_exact() -> None:
    for scalar_weight, helical_weight in (
        (Fraction(3), Fraction(0)),
        (Fraction(5), Fraction(2)),
        (Fraction(7, 3), Fraction(-7, 3)),
    ):
        positive_helicity = scalar_weight + helical_weight
        negative_helicity = scalar_weight - helical_weight
        assert positive_helicity >= 0
        assert negative_helicity >= 0
        assert scalar_weight >= abs(helical_weight)


def test_cross_product_symbol_is_even_under_rotations_and_odd_under_reflections() -> None:
    cross_generator: Matrix3 = ((0, -1, 0), (1, 0, 0), (0, 0, 0))
    proper_rotation: Matrix3 = ((0, -1, 0), (1, 0, 0), (0, 0, 1))
    reflection: Matrix3 = ((1, 0, 0), (0, -1, 0), (0, 0, 1))

    rotated = _matrix_product(
        _matrix_product(proper_rotation, cross_generator),
        _transpose(proper_rotation),
    )
    reflected = _matrix_product(
        _matrix_product(reflection, cross_generator),
        _transpose(reflection),
    )

    assert rotated == cross_generator
    assert reflected == _negate(cross_generator)
    assert reflected != cross_generator


def test_scale_critical_radial_coordinate_is_preserved_by_integer_dilation() -> None:
    wavevector = (2, -1, 3)
    dissipation = Fraction(79, 17)
    radius_squared = sum(coordinate**2 for coordinate in wavevector)

    for dilation in (2, 3, 7):
        dilated_wavevector = tuple(dilation * coordinate for coordinate in wavevector)
        dilated_radius_squared = sum(coordinate**2 for coordinate in dilated_wavevector)
        dilated_dissipation = dilation**2 * dissipation
        assert Fraction(dilated_radius_squared, 1) / dilated_dissipation == (
            Fraction(radius_squared, 1) / dissipation
        )


def test_proof_records_the_sharp_surviving_boundary() -> None:
    proof = PROOF_PATH.read_text()
    assert "K_D(k,l)=0" in proof
    assert "a>=|b|" in proof
    assert "State-dependent equivariant kernels" in proof
    assert "does not solve the Clay Millennium problem" in proof
