from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Self, cast

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(ge=1)]
type MatrixIndex = int
type AmplitudeVector = tuple[Rational, Rational, Rational, Rational, Rational]
type RationalRow = tuple[Rational, Rational, Rational, Rational, Rational]
type RationalMatrix = tuple[RationalRow, RationalRow, RationalRow, RationalRow, RationalRow]
type DynamicMatrix = tuple[tuple[Rational, ...], ...]
type ExactField = exact.ExactField
type FieldFunctional = Callable[[AmplitudeVector], Rational]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "balanced-multiseed-second-jet-obstruction.md"
)
BASE_SHELL_SQUARED = 10
SCALAR_SHELL_SQUARED = 65
LOW_CUTOFF = 4
BASE_MODES = (
    ((-3, -1, 0), (1, -3, 0)),
    ((-3, 1, 0), (-1, -3, 0)),
)
SCALAR_MODES = ((-8, -1, 0), (-8, 1, 0), (-7, -4, 0), (-4, -7, 0), (-1, -8, 0))
WITNESS: AmplitudeVector = (
    Fraction(35),
    Fraction(35),
    Fraction(5),
    Fraction(7),
    Fraction(16),
)
SCALED_WITNESS = cast(
    AmplitudeVector,
    tuple(amplitude / 100 for amplitude in WITNESS),
)
FIRST_JET_MATRIX: RationalMatrix = (
    (Fraction(5840), Fraction(-11552), Fraction(), Fraction(), Fraction()),
    (Fraction(-11552), Fraction(5840), Fraction(), Fraction(), Fraction()),
    (Fraction(), Fraction(), Fraction(15440), Fraction(), Fraction()),
    (Fraction(), Fraction(), Fraction(), Fraction(36560), Fraction()),
    (Fraction(), Fraction(), Fraction(), Fraction(), Fraction(46160)),
)
SECOND_JET_MATRIX: RationalMatrix = (
    (Fraction(-3026144), Fraction(4188992), Fraction(), Fraction(), Fraction()),
    (Fraction(4188992), Fraction(-3026144), Fraction(), Fraction(), Fraction()),
    (Fraction(), Fraction(), Fraction(-6551264), Fraction(), Fraction()),
    (Fraction(), Fraction(), Fraction(), Fraction(-12887264), Fraction()),
    (Fraction(), Fraction(), Fraction(), Fraction(), Fraction(-15122144)),
)


class ScaledBalancedLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    cutoff: PositiveInteger
    low_energy: Rational
    enstrophy: Rational
    palinstrophy: Rational
    normalized_palinstrophy: Rational
    stretching: Rational
    stretching_first: Rational
    stretching_second: Rational
    flux: Rational
    flux_first: Rational
    flux_second: Rational
    bracket_second: Rational
    signal_second_fourth: Rational

    @model_validator(mode="after")
    def has_the_clean_p2_balanced_launch(self) -> Self:
        if (self.cutoff, self.low_energy) != (LOW_CUTOFF, Fraction(20)):
            raise ValueError("the clean cutoff packet changed")
        if (self.enstrophy, self.palinstrophy) != (
            Fraction(21807, 50),
            Fraction(63491, 10),
        ):
            raise ValueError("the scaled launch norms changed")
        if self.normalized_palinstrophy != self.palinstrophy / self.enstrophy:
            raise ValueError("the normalized palinstrophy is inconsistent")
        if self.normalized_palinstrophy > self.cutoff**2:
            raise ValueError("the scaled packet lost P2")
        if (
            self.stretching,
            self.stretching_first,
            self.flux,
            self.flux_first,
            self.flux_second,
        ) != (Fraction(), Fraction(), Fraction(), Fraction(), Fraction()):
            raise ValueError("the launch cancellation changed")
        if self.stretching_second != Fraction(-4543872, 25):
            raise ValueError("the negative stretching second jet changed")
        if self.bracket_second != Fraction(-121169920, 7269):
            raise ValueError("the negative bracket second jet changed")
        expected_signal = self.palinstrophy * self.bracket_second**4 / self.enstrophy**5
        if self.signal_second_fourth != expected_signal:
            raise ValueError("the signal second jet has the wrong scaling")
        return self


def _real_vector(value: tuple[int, int, int]) -> exact.ExactVector:
    return cast(
        exact.ExactVector,
        tuple((Fraction(component), Fraction()) for component in value),
    )


def _base_field() -> ExactField:
    field: ExactField = {}
    for mode, coefficient in BASE_MODES:
        exact._set_hermitian_mode(field, mode, _real_vector(coefficient))
    return field


def _packet_field(amplitudes: AmplitudeVector) -> ExactField:
    field = _base_field()
    for mode, amplitude in zip(SCALAR_MODES, amplitudes, strict=True):
        exact._set_hermitian_mode(
            field,
            mode,
            (
                exact.ZERO_GAUSSIAN,
                exact.ZERO_GAUSSIAN,
                (amplitude, Fraction()),
            ),
        )
    return field


def _actual_first(field: ExactField) -> ExactField:
    return moving._add(
        exact._nonlinear(field),
        moving._scale(moving._lambda(field), Fraction(-1)),
    )


def _actual_second(field: ExactField, first: ExactField) -> ExactField:
    return moving._add(
        exact._linearized_nonlinear(field, first),
        moving._scale(moving._lambda(first), Fraction(-1)),
    )


def _stretching_first(amplitudes: AmplitudeVector) -> Rational:
    field = _packet_field(amplitudes)
    return moving._stretching_derivative(field, _actual_first(field))


def _stretching_second(amplitudes: AmplitudeVector) -> Rational:
    field = _packet_field(amplitudes)
    first = _actual_first(field)
    second = _actual_second(field, first)
    return moving._stretching_second_derivative(
        field,
        first,
        first,
    ) + moving._stretching_derivative(field, second)


def _basis_vector(index: MatrixIndex) -> AmplitudeVector:
    return cast(
        AmplitudeVector,
        tuple(Fraction(index == position) for position in range(5)),
    )


def _add_vector(left: AmplitudeVector, right: AmplitudeVector) -> AmplitudeVector:
    return cast(
        AmplitudeVector,
        tuple(left[index] + right[index] for index in range(5)),
    )


def _matrix_from_quadratic(functional: FieldFunctional) -> RationalMatrix:
    basis = tuple(_basis_vector(index) for index in range(5))
    diagonal = tuple(functional(vector) for vector in basis)
    rows: list[RationalRow] = []
    for left in range(5):
        row: list[Rational] = []
        for right in range(5):
            if left == right:
                row.append(diagonal[left])
            else:
                mixed = functional(_add_vector(basis[left], basis[right]))
                row.append((mixed - diagonal[left] - diagonal[right]) / 2)
        rows.append(cast(RationalRow, tuple(row)))
    return cast(RationalMatrix, tuple(rows))


def _matrix_vector(matrix: RationalMatrix, vector: AmplitudeVector) -> AmplitudeVector:
    return cast(
        AmplitudeVector,
        tuple(
            sum(
                (matrix[row][column] * vector[column] for column in range(5)),
                start=Fraction(),
            )
            for row in range(5)
        ),
    )


def _quadratic(matrix: RationalMatrix, vector: AmplitudeVector) -> Rational:
    product = _matrix_vector(matrix, vector)
    return sum(
        (vector[index] * product[index] for index in range(5)),
        start=Fraction(),
    )


def _low_flux(field: ExactField, cutoff: PositiveInteger) -> Rational:
    return jet._l2_inner(b37._sharp_low(field, cutoff), exact._nonlinear(field))


def _low_flux_first(field: ExactField, first: ExactField, cutoff: PositiveInteger) -> Rational:
    return jet._l2_inner(
        b37._sharp_low(first, cutoff),
        exact._nonlinear(field),
    ) + jet._l2_inner(
        b37._sharp_low(field, cutoff),
        exact._linearized_nonlinear(field, first),
    )


def _low_flux_second(
    field: ExactField,
    first: ExactField,
    second: ExactField,
    cutoff: PositiveInteger,
) -> Rational:
    nonlinear = exact._nonlinear(field)
    linearized = exact._linearized_nonlinear(field, first)
    return (
        2 * jet._l2_inner(b37._sharp_low(first, cutoff), linearized)
        + jet._l2_inner(
            b37._sharp_low(field, cutoff),
            exact._linearized_nonlinear(first, first),
        )
        + jet._l2_inner(b37._sharp_low(second, cutoff), nonlinear)
        + jet._l2_inner(
            b37._sharp_low(field, cutoff),
            exact._linearized_nonlinear(field, second),
        )
    )


def _lattice_shell(radius_squared: PositiveInteger) -> tuple[exact.Mode, ...]:
    radius = math.isqrt(radius_squared)
    return tuple(
        sorted(
            (first, second, 0)
            for first in range(-radius, radius + 1)
            for second in range(-radius, radius + 1)
            if first * first + second * second == radius_squared
        )
    )


def _determinant(left: exact.Mode, right: exact.Mode) -> Rational:
    return Fraction(left[0] * right[1] - left[1] * right[0])


def _transport_matrix_for_outputs(
    base_modes: tuple[exact.Mode, ...],
    scalar_modes: tuple[exact.Mode, ...],
    outputs: tuple[exact.Mode, ...],
) -> DynamicMatrix:
    return tuple(
        tuple(
            sum(
                (
                    _determinant(base_mode, scalar_mode)
                    for base_mode in base_modes
                    if exact._add_modes(base_mode, scalar_mode) == output
                ),
                start=Fraction(),
            )
            for scalar_mode in scalar_modes
        )
        for output in outputs
    )


def _off_radial_outputs(
    base_modes: tuple[exact.Mode, ...],
    scalar_modes: tuple[exact.Mode, ...],
    scalar_radius_squared: PositiveInteger,
) -> tuple[exact.Mode, ...]:
    return tuple(
        sorted(
            {
                exact._add_modes(base_mode, scalar_mode)
                for base_mode in base_modes
                for scalar_mode in scalar_modes
                if exact._mode_squared(exact._add_modes(base_mode, scalar_mode))
                != scalar_radius_squared
            }
        )
    )


def _off_radial_transport_matrix(
    base_modes: tuple[exact.Mode, ...],
    scalar_modes: tuple[exact.Mode, ...],
    scalar_radius_squared: PositiveInteger,
) -> DynamicMatrix:
    return _transport_matrix_for_outputs(
        base_modes,
        scalar_modes,
        _off_radial_outputs(base_modes, scalar_modes, scalar_radius_squared),
    )


def _outside_support_outputs(
    base_modes: tuple[exact.Mode, ...],
    scalar_modes: tuple[exact.Mode, ...],
) -> tuple[exact.Mode, ...]:
    scalar_support = set(scalar_modes)
    return tuple(
        sorted(
            {
                exact._add_modes(base_mode, scalar_mode)
                for base_mode in base_modes
                for scalar_mode in scalar_modes
                if exact._add_modes(base_mode, scalar_mode) not in scalar_support
            }
        )
    )


def _matrix_rank(matrix: DynamicMatrix) -> NonnegativeInteger:
    rows = [list(row) for row in matrix]
    if not rows:
        return 0
    row_count = len(rows)
    column_count = len(rows[0])
    pivot_row = 0
    for column in range(column_count):
        pivot = next(
            (row for row in range(pivot_row, row_count) if rows[row][column]),
            None,
        )
        if pivot is None:
            continue
        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        pivot_value = rows[pivot_row][column]
        rows[pivot_row] = [value / pivot_value for value in rows[pivot_row]]
        for row in range(row_count):
            if row == pivot_row or not rows[row][column]:
                continue
            factor = rows[row][column]
            rows[row] = [
                rows[row][index] - factor * rows[pivot_row][index] for index in range(column_count)
            ]
        pivot_row += 1
        if pivot_row == row_count:
            break
    return pivot_row


def _dynamic_matrix_vector(
    matrix: DynamicMatrix,
    vector: tuple[Rational, ...],
) -> tuple[Rational, ...]:
    return tuple(
        sum(
            (row[index] * vector[index] for index in range(len(vector))),
            start=Fraction(),
        )
        for row in matrix
    )


def test_exact_finite_matrices_cover_the_strict_dark_classification_boundaries() -> None:
    scalar_modes = _lattice_shell(25)
    axis_cross = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))
    shear = ((1, 0, 0), (-1, 0, 0))
    diagonal_cross = ((1, 1, 0), (-1, -1, 0), (1, -1, 0), (-1, 1, 0))
    assert len(scalar_modes) == 12
    assert _matrix_rank(_off_radial_transport_matrix(axis_cross, scalar_modes, 25)) == 12
    shear_matrix = _off_radial_transport_matrix(shear, scalar_modes, 25)
    assert _matrix_rank(shear_matrix) == 10
    parallel_indices = {
        index for index, mode in enumerate(scalar_modes) if mode in {(-5, 0, 0), (5, 0, 0)}
    }
    assert parallel_indices == {0, 11}
    assert all(all(row[index] == 0 for row in shear_matrix) for index in parallel_indices)
    assert _matrix_rank(_off_radial_transport_matrix(diagonal_cross, scalar_modes, 25)) == 12


def test_individual_child_collision_does_not_create_a_strict_dark_state() -> None:
    base_modes = ((0, 1, 0), (0, -1, 0))
    scalar_modes = _lattice_shell(2)
    outputs = _off_radial_outputs(base_modes, scalar_modes, 2)
    matrix = _transport_matrix_for_outputs(base_modes, scalar_modes, outputs)
    assert len(scalar_modes) == 4
    collision_row = matrix[outputs.index((-1, 0, 0))]
    assert collision_row == (
        Fraction(1),
        Fraction(-1),
        Fraction(),
        Fraction(),
    )
    cancelling_vector = (Fraction(1), Fraction(1), Fraction(), Fraction())
    assert (
        sum(
            (collision_row[index] * cancelling_vector[index] for index in range(4)),
            start=Fraction(),
        )
        == 0
    )
    assert any(_dynamic_matrix_vector(matrix, cancelling_vector))
    assert _matrix_rank(matrix) == 4


def test_stronger_literal_support_complement_retains_on_shell_leakage() -> None:
    base_modes = ((1, 1, 0), (-1, -1, 0))
    scalar_modes = ((-4, 3, 0), (4, -3, 0))
    outputs = _outside_support_outputs(base_modes, scalar_modes)
    matrix = _transport_matrix_for_outputs(base_modes, scalar_modes, outputs)
    on_shell_output = (-3, 4, 0)
    radial_output = (-5, 2, 0)
    assert exact._mode_squared(on_shell_output) == 25
    assert on_shell_output not in scalar_modes
    assert matrix[outputs.index(on_shell_output)] == (Fraction(7), Fraction())
    assert matrix[outputs.index(radial_output)] == (Fraction(-7), Fraction())
    assert _matrix_rank(matrix) == 2


def test_repository_engine_reconstructs_balanced_first_and_second_jet_matrices() -> None:
    assert exact._nonlinear(_base_field()) == {}
    assert _matrix_from_quadratic(_stretching_first) == FIRST_JET_MATRIX
    assert _matrix_from_quadratic(_stretching_second) == SECOND_JET_MATRIX


def test_rational_witness_cancels_first_jet_but_retains_same_shell_transport() -> None:
    field = _packet_field(WITNESS)
    nonlinear = exact._nonlinear(field)
    first = _actual_first(field)
    assert moving._inner(field, nonlinear) == 0
    assert moving._stretching_derivative(field, first) == 0
    assert _quadratic(FIRST_JET_MATRIX, WITNESS) == 0
    assert {
        mode: coefficient[2]
        for mode, coefficient in nonlinear.items()
        if exact._mode_squared(mode) == SCALAR_SHELL_SQUARED
    } == {
        (-4, -7, 0): (Fraction(), Fraction(-400)),
        (-1, -8, 0): (Fraction(), Fraction(-175)),
        (1, 8, 0): (Fraction(), Fraction(175)),
        (4, 7, 0): (Fraction(), Fraction(400)),
    }


def test_every_balanced_state_in_the_real_sector_has_negative_second_jet() -> None:
    ratio = Fraction(581424, 2856)
    assert ratio == Fraction(24226, 119)
    eliminated_coefficients = (
        Fraction(-3607568) + ratio * 8696,
        Fraction(-6551264) + ratio * 15440,
        Fraction(-12887264) + ratio * 36560,
        Fraction(-15122144) + ratio * 46160,
    )
    assert eliminated_coefficients == (
        Fraction(-218631296, 119),
        Fraction(-405550976, 119),
        Fraction(-647881856, 119),
        Fraction(-681262976, 119),
    )
    assert _quadratic(SECOND_JET_MATRIX, WITNESS) == -1817548800


@pytest.mark.parametrize(
    "slope", [Fraction(-2), Fraction(-1), Fraction(), Fraction(3, 5), Fraction(2)]
)
def test_balanced_packet_lies_on_a_rational_transporting_family(slope: Rational) -> None:
    displacement = -Fraction(6398 + 18464 * slope, 457 + 577 * slope**2)
    fourth = Fraction(7) + displacement
    fifth = Fraction(16) + slope * displacement
    candidate: AmplitudeVector = (
        Fraction(35),
        Fraction(35),
        Fraction(5),
        fourth,
        fifth,
    )
    assert _quadratic(FIRST_JET_MATRIX, candidate) == 0
    assert (fourth, fifth) != (Fraction(), Fraction())
    nonlinear = exact._nonlinear(_packet_field(candidate))
    assert nonlinear[(-4, -7, 0)][2] == (Fraction(), -25 * fifth)
    assert nonlinear[(-1, -8, 0)][2] == (Fraction(), -25 * fourth)
    assert nonlinear[(1, 8, 0)][2] == (Fraction(), 25 * fourth)
    assert nonlinear[(4, 7, 0)][2] == (Fraction(), 25 * fifth)


def test_clean_cutoff_scaled_packet_satisfies_p2_and_bends_negative() -> None:
    field = _packet_field(SCALED_WITNESS)
    first = _actual_first(field)
    second = _actual_second(field, first)
    low_energy = Fraction(1, 2) * jet._l2_inner(
        b37._sharp_low(field, LOW_CUTOFF),
        b37._sharp_low(field, LOW_CUTOFF),
    )
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching_second = moving._stretching_second_derivative(
        field,
        first,
        first,
    ) + moving._stretching_derivative(field, second)
    flux = _low_flux(field, LOW_CUTOFF)
    flux_first = _low_flux_first(field, first, LOW_CUTOFF)
    flux_second = _low_flux_second(field, first, second, LOW_CUTOFF)
    bracket_second = 2 * low_energy * stretching_second / enstrophy - flux_second
    signal_second_fourth = palinstrophy * bracket_second**4 / enstrophy**5
    packet = ScaledBalancedLedger(
        cutoff=LOW_CUTOFF,
        low_energy=low_energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        normalized_palinstrophy=palinstrophy / enstrophy,
        stretching=moving._inner(field, exact._nonlinear(field)),
        stretching_first=moving._stretching_derivative(field, first),
        stretching_second=stretching_second,
        flux=flux,
        flux_first=flux_first,
        flux_second=flux_second,
        bracket_second=bracket_second,
        signal_second_fourth=signal_second_fourth,
    )
    assert packet.normalized_palinstrophy == Fraction(317455, 21807)
    assert packet.signal_second_fourth == Fraction(
        427702189670707161026498375188480000000000000,
        13768235737815814259062124808626146047,
    )


def test_scaled_packet_keeps_nonzero_same_shell_transport() -> None:
    nonlinear = exact._nonlinear(_packet_field(SCALED_WITNESS))
    assert nonlinear[(-4, -7, 0)][2] == (Fraction(), Fraction(-4))
    assert nonlinear[(-1, -8, 0)][2] == (Fraction(), Fraction(-7, 4))


def test_first_child_radii_make_q4_clean() -> None:
    nonlinear = exact._nonlinear(_packet_field(WITNESS))
    child_radii = {exact._mode_squared(mode) for mode in nonlinear}
    assert child_radii == {25, 29, 37, 41, 53, 65, 85, 97, 109, 113, 125}
    assert min(child_radii) > LOW_CUTOFF**2 >= BASE_SHELL_SQUARED


def test_inward_children_create_the_exact_low_flux_first_jet() -> None:
    field = _packet_field(WITNESS)
    first = _actual_first(field)
    assert _low_flux_first(field, first, 8) == 911370
    assert _low_flux_first(field, first, 9) == -822220


def test_proof_keeps_the_strict_and_balanced_boundaries_separate() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases: Iterable[str] = (
        "Universal strict-dark classification",
        "only a shear remains",
        "Signed radial defects can nevertheless balance",
        "nonzero same-shell transport",
        "rational family",
        "complete real five-amplitude sector",
        "eta=1` instance of P2",
        "zero positive-chart margins",
        "not a growing-depth terminal chain",
        "No centered-P1 theorem or counterexample",
        "Clay solution",
    )
    assert all(phrase in proof for phrase in required_phrases)


def test_scaled_ledger_rejects_a_nonnegative_second_jet() -> None:
    with pytest.raises(ValueError, match="negative stretching second jet"):
        ScaledBalancedLedger(
            cutoff=LOW_CUTOFF,
            low_energy=Fraction(20),
            enstrophy=Fraction(21807, 50),
            palinstrophy=Fraction(63491, 10),
            normalized_palinstrophy=Fraction(317455, 21807),
            stretching=Fraction(),
            stretching_first=Fraction(),
            stretching_second=Fraction(),
            flux=Fraction(),
            flux_first=Fraction(),
            flux_second=Fraction(),
            bracket_second=Fraction(-121169920, 7269),
            signal_second_fourth=Fraction(),
        )
