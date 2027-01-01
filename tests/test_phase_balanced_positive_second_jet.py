from __future__ import annotations

from collections.abc import Iterable
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_balanced_multiseed_second_jet_obstruction as b42
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=1)]
type PhaseAmplitudes = tuple[
    exact.Gaussian,
    exact.Gaussian,
    exact.Gaussian,
    exact.Gaussian,
    exact.Gaussian,
]
type ExactField = exact.ExactField
type TransportEdge = tuple[exact.Mode, exact.Mode]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "phase-balanced-positive-second-jet.md"
)
BASE_SHELL_SQUARED = 10
SCALAR_SHELL_SQUARED = 65
BASE_STRENGTH = 61
SCALAR_SCALE = Fraction(1, 100)
LOW_CUTOFF = 4
ZERO = Fraction()
PHASE_AMPLITUDES: PhaseAmplitudes = (
    (Fraction(35), ZERO),
    (Fraction(35), ZERO),
    (Fraction(5), ZERO),
    (Fraction(7), ZERO),
    (ZERO, Fraction(-16)),
)
DEFECT_NORM_SQUARED = Fraction(1817548800)
CUBIC_RETURN = Fraction(30191616)
STRENGTH_THRESHOLD = Fraction(295825, 4914)
STRETCHING_TAYLOR_COEFFICIENT = Fraction(2807003328, 625)
BRACKET_TAYLOR_COEFFICIENT = Fraction(55705916711936, 124036345)
DELTA_FORWARD_LIMIT = Fraction(7442000, 74421807)
GAMMA_FORWARD_LIMIT = Fraction(5539210500110000, 5538605357145249)


class PhaseEscapeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    base_strength: PositiveInteger
    scalar_scale: Rational
    cutoff: PositiveInteger
    defect_norm_squared: Rational
    cubic_return: Rational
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
    def has_the_exact_phase_escape_and_clean_signal(self) -> Self:
        if (self.base_strength, self.scalar_scale, self.cutoff) != (
            BASE_STRENGTH,
            SCALAR_SCALE,
            LOW_CUTOFF,
        ):
            raise ValueError("the phase-escape parameters changed")
        if (self.defect_norm_squared, self.cubic_return) != (
            DEFECT_NORM_SQUARED,
            CUBIC_RETURN,
        ):
            raise ValueError("the operator coefficients changed")
        if (self.low_energy, self.enstrophy, self.palinstrophy) != (
            Fraction(74420),
            Fraction(74421807, 50),
            Fraction(148863491, 10),
        ):
            raise ValueError("the scaled launch norms changed")
        if self.normalized_palinstrophy != self.palinstrophy / self.enstrophy:
            raise ValueError("the normalized palinstrophy is inconsistent")
        if self.normalized_palinstrophy >= self.cutoff**2:
            raise ValueError("the scaled packet lost strict P2")
        if (
            self.stretching,
            self.stretching_first,
            self.flux,
            self.flux_first,
            self.flux_second,
        ) != (ZERO, ZERO, ZERO, ZERO, ZERO):
            raise ValueError("the balanced clean launch changed")
        if self.stretching_second != Fraction(5614006656, 625):
            raise ValueError("the positive stretching second jet changed")
        if self.bracket_second != Fraction(111411833423872, 124036345):
            raise ValueError("the positive bracket second jet changed")
        expected_signal = self.palinstrophy * self.bracket_second**4 / self.enstrophy**5
        if self.signal_second_fourth != expected_signal:
            raise ValueError("the signal second jet has the wrong scaling")
        return self


def _scaled_gaussian(value: exact.Gaussian, scale: Rational) -> exact.Gaussian:
    return value[0] * scale, value[1] * scale


def _base_field(strength: Rational) -> ExactField:
    return moving._scale(b42._base_field(), strength)


def _scalar_field(
    scale: Rational,
    amplitudes: PhaseAmplitudes = PHASE_AMPLITUDES,
) -> ExactField:
    field: ExactField = {}
    for mode, amplitude in zip(b42.SCALAR_MODES, amplitudes, strict=True):
        scaled = _scaled_gaussian(amplitude, scale)
        if scaled == exact.ZERO_GAUSSIAN:
            continue
        exact._set_hermitian_mode(
            field,
            mode,
            (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, scaled),
        )
    return field


def _packet_field(
    strength: Rational,
    scalar_scale: Rational,
    amplitudes: PhaseAmplitudes = PHASE_AMPLITUDES,
) -> ExactField:
    return moving._add(_base_field(strength), _scalar_field(scalar_scale, amplitudes))


def _actual_second_jet(field: ExactField) -> Rational:
    first = b42._actual_first(field)
    second = b42._actual_second(field, first)
    return moving._stretching_second_derivative(
        field,
        first,
        first,
    ) + moving._stretching_derivative(field, second)


def _advection(base: ExactField, scalar: ExactField) -> ExactField:
    return exact._nonlinear(moving._add(base, scalar))


def _operator_terms(
    strength: Rational,
    amplitudes: PhaseAmplitudes = PHASE_AMPLITUDES,
) -> tuple[Rational, Rational, Rational]:
    base = _base_field(strength)
    scalar = _scalar_field(Fraction(1), amplitudes)
    advected = _advection(base, scalar)
    advected_twice = _advection(base, advected)
    defect = moving._add(
        moving._lambda(advected),
        moving._scale(advected, Fraction(-SCALAR_SHELL_SQUARED)),
    )
    first_jet = jet._l2_inner(advected, defect)
    defect_norm_squared = jet._l2_inner(defect, defect)
    cubic_return = 3 * jet._l2_inner(defect, advected_twice)
    return first_jet, defect_norm_squared, cubic_return


def _operator_identity_rhs(
    strength: Rational,
    amplitudes: PhaseAmplitudes = PHASE_AMPLITUDES,
) -> Rational:
    first_jet, defect_norm_squared, cubic_return = _operator_terms(strength, amplitudes)
    return (
        cubic_return
        - defect_norm_squared
        - (3 * BASE_SHELL_SQUARED + 4 * SCALAR_SHELL_SQUARED) * first_jet
    )


def _same_shell_transport(field: ExactField) -> dict[exact.Mode, exact.Gaussian]:
    return {
        mode: coefficient[2]
        for mode, coefficient in exact._nonlinear(field).items()
        if exact._mode_squared(mode) == SCALAR_SHELL_SQUARED
    }


def _transport_edges() -> set[TransportEdge]:
    base = b42._base_field()
    scalar_support = set(b42.SCALAR_MODES) | {
        (-mode[0], -mode[1], -mode[2]) for mode in b42.SCALAR_MODES
    }
    return {
        (scalar_mode, output)
        for base_mode, velocity in base.items()
        for scalar_mode in scalar_support
        if (output := exact._add_modes(base_mode, scalar_mode)) in scalar_support
        and exact._vector_dot(velocity, exact._mode_vector(scalar_mode)) != exact.ZERO_GAUSSIAN
    }


@pytest.mark.parametrize(
    "amplitudes",
    [
        PHASE_AMPLITUDES,
        (
            (Fraction(1), ZERO),
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
        ),
    ],
)
def test_general_operator_identity_matches_the_actual_navier_stokes_second_jet(
    amplitudes: PhaseAmplitudes,
) -> None:
    field = _packet_field(Fraction(2), Fraction(1), amplitudes)
    assert _actual_second_jet(field) == _operator_identity_rhs(Fraction(2), amplitudes)


def test_phase_rotated_packet_is_balanced_and_has_exact_operator_coefficients() -> None:
    scaled_scalar = _scalar_field(SCALAR_SCALE)
    assert scaled_scalar[(-1, -8, 0)][2] == (ZERO, Fraction(-4, 25))
    assert scaled_scalar[(1, 8, 0)][2] == (ZERO, Fraction(4, 25))
    first_jet, defect_norm_squared, cubic_return = _operator_terms(Fraction(1))
    assert first_jet == 0
    assert defect_norm_squared == DEFECT_NORM_SQUARED
    assert cubic_return == CUBIC_RETURN


def test_base_strength_scaling_crosses_at_the_exact_minimal_integer() -> None:
    assert STRENGTH_THRESHOLD == DEFECT_NORM_SQUARED / CUBIC_RETURN
    assert Fraction(60) < STRENGTH_THRESHOLD < Fraction(61)
    for strength in (Fraction(1), Fraction(60), Fraction(61)):
        field = _packet_field(strength, Fraction(1))
        expected = strength**2 * (strength * CUBIC_RETURN - DEFECT_NORM_SQUARED)
        assert moving._stretching_derivative(field, b42._actual_first(field)) == 0
        assert _actual_second_jet(field) == expected
    assert _actual_second_jet(_packet_field(Fraction(60), Fraction(1))) < 0
    assert _actual_second_jet(_packet_field(Fraction(61), Fraction(1))) == 89824106496


def test_strength_sixty_one_retains_exact_same_shell_transport() -> None:
    assert _same_shell_transport(_packet_field(Fraction(61), Fraction(1))) == {
        (-4, -7, 0): (Fraction(-24400), ZERO),
        (-1, -8, 0): (ZERO, Fraction(-10675)),
        (1, 8, 0): (ZERO, Fraction(10675)),
        (4, 7, 0): (Fraction(-24400), ZERO),
    }
    assert _same_shell_transport(_packet_field(Fraction(61), SCALAR_SCALE)) == {
        (-4, -7, 0): (Fraction(-244), ZERO),
        (-1, -8, 0): (ZERO, Fraction(-427, 4)),
        (1, 8, 0): (ZERO, Fraction(427, 4)),
        (4, 7, 0): (Fraction(-244), ZERO),
    }


def test_same_shell_graph_is_exactly_two_reciprocal_cycles() -> None:
    assert _transport_edges() == {
        ((-4, -7, 0), (-1, -8, 0)),
        ((-1, -8, 0), (-4, -7, 0)),
        ((1, 8, 0), (4, 7, 0)),
        ((4, 7, 0), (1, 8, 0)),
    }


def test_scaled_packet_has_clean_q4_p2_and_positive_full_signal_second_jet() -> None:
    field = _packet_field(Fraction(BASE_STRENGTH), SCALAR_SCALE)
    first = b42._actual_first(field)
    second = b42._actual_second(field, first)
    nonlinear = exact._nonlinear(field)
    low = b37._sharp_low(field, LOW_CUTOFF)
    low_energy = Fraction(1, 2) * jet._l2_inner(low, low)
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching_second = moving._stretching_second_derivative(
        field,
        first,
        first,
    ) + moving._stretching_derivative(field, second)
    flux = b42._low_flux(field, LOW_CUTOFF)
    flux_first = b42._low_flux_first(field, first, LOW_CUTOFF)
    flux_second = b42._low_flux_second(field, first, second, LOW_CUTOFF)
    bracket_second = 2 * low_energy * stretching_second / enstrophy - flux_second
    signal_second_fourth = palinstrophy * bracket_second**4 / enstrophy**5
    child_radii = {exact._mode_squared(mode) for mode in nonlinear}
    ledger = PhaseEscapeLedger(
        base_strength=BASE_STRENGTH,
        scalar_scale=SCALAR_SCALE,
        cutoff=LOW_CUTOFF,
        defect_norm_squared=DEFECT_NORM_SQUARED,
        cubic_return=CUBIC_RETURN,
        low_energy=low_energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        normalized_palinstrophy=palinstrophy / enstrophy,
        stretching=moving._inner(field, nonlinear),
        stretching_first=moving._stretching_derivative(field, first),
        stretching_second=stretching_second,
        flux=flux,
        flux_first=flux_first,
        flux_second=flux_second,
        bracket_second=bracket_second,
        signal_second_fourth=signal_second_fourth,
    )
    assert child_radii == {25, 29, 37, 41, 53, 65, 85, 97, 109, 113, 125}
    assert min(child_radii) > LOW_CUTOFF**2 >= BASE_SHELL_SQUARED
    assert ledger.normalized_palinstrophy == Fraction(744317455, 74421807)
    assert ledger.stretching_second / 2 == STRETCHING_TAYLOR_COEFFICIENT
    assert ledger.bracket_second / 2 == BRACKET_TAYLOR_COEFFICIENT
    assert ledger.bracket_second / ledger.stretching_second == DELTA_FORWARD_LIMIT
    assert ledger.normalized_palinstrophy * DELTA_FORWARD_LIMIT == GAMMA_FORWARD_LIMIT
    assert ledger.signal_second_fourth == Fraction(
        1146788920388385535944472660559583301736130784673539690683223244800000,
        864603277483302316578471459697063449940982155839637913465092367746047,
    )


def test_ledger_rejects_a_nonpositive_second_jet() -> None:
    with pytest.raises(ValueError, match="positive stretching second jet"):
        PhaseEscapeLedger(
            base_strength=BASE_STRENGTH,
            scalar_scale=SCALAR_SCALE,
            cutoff=LOW_CUTOFF,
            defect_norm_squared=DEFECT_NORM_SQUARED,
            cubic_return=CUBIC_RETURN,
            low_energy=Fraction(74420),
            enstrophy=Fraction(74421807, 50),
            palinstrophy=Fraction(148863491, 10),
            normalized_palinstrophy=Fraction(744317455, 74421807),
            stretching=ZERO,
            stretching_first=ZERO,
            stretching_second=ZERO,
            flux=ZERO,
            flux_first=ZERO,
            flux_second=ZERO,
            bracket_second=Fraction(111411833423872, 124036345),
            signal_second_fourth=ZERO,
        )


def test_proof_freezes_the_exact_scope_and_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases: Iterable[str] = (
        "Universal launch identity",
        "minimal positive integer strength",
        "two reciprocal cycles",
        "not a growing-depth transport graph",
        "punctured forward positive chart",
        "launch sigma is zero",
        "no universal residence length",
        "not a centered-P1 theorem or counterexample",
        "global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
