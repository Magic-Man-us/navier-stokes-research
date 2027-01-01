from __future__ import annotations

from fractions import Fraction
from functools import cache
from math import comb, factorial
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_b46_paired_wiener_five_residence as b49
import test_b46_scalar_scale_residence_optimization as b48
import test_b46_wiener_residence_majorant as b47
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveModeSize = Annotated[int, Field(gt=0)]
type Shift = tuple[int, int]
type WordCollection = tuple[b49.OperatorWord, ...]
type RationalSequence = tuple[Rational, ...]
type Polynomial = tuple[Rational, ...]
type PolynomialSequence = tuple[Polynomial, ...]
type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "b46-time-weighted-wiener-four-residence.md"
)
CANDIDATE_SCALE = Fraction(20)
PROMOTED_RESIDENCE = Fraction(1, 10**27)
PARABOLIC_RESIDENCE = 16 * PROMOTED_RESIDENCE
IMPROVEMENT_FACTOR = Fraction(500000, 121)
MOMENT_ORDER = 4
INITIAL_WIENER_FOUR_PER_SCALE = Fraction(172 * 10**4 + 24 * 12**4)
UNIFORM_WIENER_FOUR_PER_SCALE = 2 * INITIAL_WIENER_FOUR_PER_SCALE


class TimeWeightedMajorants(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: PolynomialSequence
    enstrophy: PolynomialSequence
    palinstrophy: PolynomialSequence
    stretching: PolynomialSequence
    flux: PolynomialSequence
    signal: PolynomialSequence


class TimeWeightedCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    scale: PositiveRational
    moment_window: PositiveRational
    stretching_window: PositiveRational
    signal_window: PositiveRational
    p2_window: PositiveRational
    preliminary_window: PositiveRational
    h_window: PositiveRational
    admissible_window: PositiveRational
    promoted_residence: PositiveRational
    parabolic_residence: PositiveRational
    improvement_factor: PositiveRational
    stretching_second: PositiveRational
    signal_second: PositiveRational
    gamma_second: PositiveRational
    stretching_third_bound: PositiveRational
    signal_third_bound: PositiveRational
    palinstrophy_first_bound: PositiveRational
    enstrophy_first_bound: PositiveRational
    coupled_remainder_constant: PositiveRational

    @model_validator(mode="after")
    def exact_windows_and_promotion(self) -> Self:
        expected_preliminary = min(
            Fraction(1),
            self.moment_window,
            self.stretching_window,
            self.signal_window,
            self.p2_window,
        )
        if self.preliminary_window != expected_preliminary:
            raise ValueError("preliminary window must be the exact non-H minimum")
        if self.h_window != self.gamma_second / (4 * self.coupled_remainder_constant):
            raise ValueError("H window must retain the exact coupled remainder constant")
        if self.admissible_window != min(self.preliminary_window, self.h_window):
            raise ValueError("admissible window must be the exact minimum")
        if self.promoted_residence > self.admissible_window:
            raise ValueError("promoted residence exceeds the exact certificate")
        if self.parabolic_residence != 16 * self.promoted_residence:
            raise ValueError("parabolic residence must equal q squared tau")
        if self.improvement_factor != self.promoted_residence / b49.PROMOTED_RESIDENCE:
            raise ValueError("improvement factor must compare against B49")
        return self


def _commutator_words(
    words: WordCollection,
    factor: Rational = Fraction(1),
) -> WordCollection:
    result: list[b49.OperatorWord] = []
    for word in words:
        shift_weight = b49._shift_weight(word.shift)
        for mode, amplitude in b49.SIGNED_BASE:
            radius = Fraction(max(abs(mode[0]), abs(mode[1])), b46.DILATION)
            transport = word.coefficient * factor * b46.STRENGTH * amplitude * radius * shift_weight
            output_shift = b49._add_shift(word.shift, mode)
            result.extend(
                (
                    b49._word(
                        output_shift,
                        10 * transport,
                        word.degree + 1,
                        word.transport_count + 1,
                    ),
                    b49._word(
                        output_shift,
                        2 * radius * shift_weight * transport,
                        word.degree + 2,
                        word.transport_count + 1,
                    ),
                )
            )
    return tuple(result)


def _pair(left: WordCollection, right: WordCollection) -> Rational:
    return b49._paired_word_bound(left, right, MOMENT_ORDER)


def _multinomial(parts: tuple[int, ...]) -> int:
    result = factorial(sum(parts))
    for part in parts:
        result //= factorial(part)
    return result


def _gaussian_l1(value: exact.Gaussian) -> Rational:
    return abs(value[0]) + abs(value[1])


@cache
def _scalar_coefficients() -> dict[str, RationalSequence]:
    jets = b49._jet_words()
    energy: list[Rational] = []
    enstrophy: list[Rational] = []
    palinstrophy: list[Rational] = []
    stretching: list[Rational] = []
    flux: list[Rational] = []
    for order in range(4):
        energy.append(
            Fraction(1, 2)
            * sum(
                (
                    Fraction(comb(order, index)) * _pair(jets[index], jets[order - index])
                    for index in range(order + 1)
                ),
                start=Fraction(),
            )
        )
        enstrophy.append(
            sum(
                (
                    Fraction(comb(order, index))
                    * _pair(jets[index], b49._apply_heat(jets[order - index]))
                    for index in range(order + 1)
                ),
                start=Fraction(),
            )
        )
        if order <= 1:
            palinstrophy.append(
                sum(
                    (
                        Fraction(comb(order, index))
                        * _pair(
                            b49._apply_heat(jets[index]),
                            b49._apply_heat(jets[order - index]),
                        )
                        for index in range(order + 1)
                    ),
                    start=Fraction(),
                )
            )
        stretching_total = Fraction()
        flux_total = Fraction()
        for left_order in range(order + 1):
            for base_order in range(order - left_order + 1):
                right_order = order - left_order - base_order
                factor = Fraction(
                    _multinomial((left_order, base_order, right_order))
                    * b47.BASE_DECAY_RATE**base_order
                )
                stretching_total += Fraction(1, 2) * _pair(
                    jets[left_order],
                    _commutator_words(jets[right_order], factor),
                )
                flux_total += _pair(
                    jets[left_order],
                    b49._apply_transport(jets[right_order], factor),
                )
        stretching.append(stretching_total)
        flux.append(flux_total)
    return {
        "energy": tuple(energy),
        "enstrophy": tuple(enstrophy),
        "palinstrophy": tuple(palinstrophy),
        "stretching": tuple(stretching),
        "flux": tuple(flux),
    }


def _poly_add(left: Polynomial, right: Polynomial) -> Polynomial:
    return tuple(
        (left[index] if index < len(left) else Fraction())
        + (right[index] if index < len(right) else Fraction())
        for index in range(max(len(left), len(right)))
    )


def _poly_scale(polynomial: Polynomial, factor: Rational) -> Polynomial:
    return tuple(factor * coefficient for coefficient in polynomial)


def _poly_product(left: Polynomial, right: Polynomial) -> Polynomial:
    result = [Fraction()] * (len(left) + len(right) - 1)
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            result[left_index + right_index] += left_value * right_value
    return tuple(result)


def _poly_value(polynomial: Polynomial, value: Rational) -> Rational:
    return sum(
        (coefficient * value**order for order, coefficient in enumerate(polynomial)),
        start=Fraction(),
    )


def _temporal_product(
    left: PolynomialSequence,
    right: PolynomialSequence,
    order: int,
) -> Polynomial:
    result: Polynomial = (Fraction(),)
    for index in range(order + 1):
        result = _poly_add(
            result,
            _poly_scale(
                _poly_product(left[index], right[order - index]),
                Fraction(comb(order, index)),
            ),
        )
    return result


@cache
def _majorants() -> TimeWeightedMajorants:
    scalar = _scalar_coefficients()
    scalar_cap_squared = UNIFORM_WIENER_FOUR_PER_SCALE**2
    energy: list[Polynomial] = []
    enstrophy: list[Polynomial] = []
    palinstrophy: list[Polynomial] = []
    stretching: list[Polynomial] = []
    flux: list[Polynomial] = []
    for order in range(4):
        base_decay = (2 * b47.BASE_DECAY_RATE) ** order
        energy.append(
            (
                b46.DILATION**2
                * Fraction(1, 2)
                * b46.STRENGTH**2
                * b48.BASE_L2_NORMALIZED
                * base_decay,
                scalar["energy"][order] * scalar_cap_squared,
            )
        )
        enstrophy.append(
            (
                b46.DILATION**4
                * b47.BASE_DECAY_RATE
                * b46.STRENGTH**2
                * b48.BASE_L2_NORMALIZED
                * base_decay,
                b46.DILATION**2 * scalar["enstrophy"][order] * scalar_cap_squared,
            )
        )
        if order <= 1:
            palinstrophy.append(
                (
                    b46.DILATION**6
                    * b47.BASE_DECAY_RATE**2
                    * b46.STRENGTH**2
                    * b48.BASE_L2_NORMALIZED
                    * base_decay,
                    b46.DILATION**4 * scalar["palinstrophy"][order] * scalar_cap_squared,
                )
            )
        stretching.append(
            (
                Fraction(),
                b46.DILATION**4 * scalar["stretching"][order] * scalar_cap_squared,
            )
        )
        flux.append(
            (
                Fraction(),
                b46.DILATION**2 * scalar["flux"][order] * scalar_cap_squared,
            )
        )
    energy_sequence = tuple(energy)
    enstrophy_sequence = tuple(enstrophy)
    stretching_sequence = tuple(stretching)
    flux_sequence = tuple(flux)
    signal = tuple(
        _poly_add(
            _poly_scale(
                _temporal_product(stretching_sequence, energy_sequence, order),
                Fraction(2),
            ),
            _temporal_product(flux_sequence, enstrophy_sequence, order),
        )
        for order in range(4)
    )
    return TimeWeightedMajorants(
        energy=energy_sequence,
        enstrophy=enstrophy_sequence,
        palinstrophy=tuple(palinstrophy),
        stretching=stretching_sequence,
        flux=flux_sequence,
        signal=signal,
    )


def _certificate(
    scale: Rational,
    promoted_residence: Rational = PROMOTED_RESIDENCE,
) -> TimeWeightedCertificate:
    if scale <= 0:
        raise ValueError("scalar scale must be positive")
    b49.ScalarScaleInput.model_validate({"lambda_scale": scale})
    y = scale**2
    majorants = _majorants()
    optimizer = b48._optimizer()
    base_energy = b46.DILATION**2 * Fraction(1, 2) * b46.STRENGTH**2 * b48.BASE_L2_NORMALIZED
    stretching_second = b46.STRETCHING_SECOND * y / (b46.DILATION**4 * b48.REFERENCE_SCALE**2)
    signal_second = 2 * base_energy * stretching_second
    gamma_second = y**2 * (optimizer.launch_positive - optimizer.launch_negative * y)
    stretching_third_bound = _poly_value(majorants.stretching[3], y)
    signal_third_bound = _poly_value(majorants.signal[3], y)
    enstrophy = (
        b46.DILATION**4 * b47.BASE_DECAY_RATE * b46.STRENGTH**2 * b48.BASE_L2_NORMALIZED
        + b46.DILATION**2 * 65 * b48.SCALAR_L2_SHAPE * y
    )
    palinstrophy = (
        b46.DILATION**6 * b47.BASE_DECAY_RATE**2 * b46.STRENGTH**2 * b48.BASE_L2_NORMALIZED
        + b46.DILATION**4 * 65**2 * b48.SCALAR_L2_SHAPE * y
    )
    enstrophy_first_bound = _poly_value(majorants.enstrophy[1], y)
    palinstrophy_first_bound = _poly_value(majorants.palinstrophy[1], y)
    moment_window = Fraction(
        1,
        4 * b46.STRENGTH**2 * b47._operator_constant(MOMENT_ORDER) ** 2,
    )
    stretching_window = 3 * stretching_second / (2 * stretching_third_bound)
    signal_window = 3 * signal_second / (2 * signal_third_bound)
    p2_margin = 16 * b46.DILATION**2 * enstrophy - palinstrophy
    p2_first_bound = 16 * b46.DILATION**2 * enstrophy_first_bound + palinstrophy_first_bound
    p2_window = p2_margin / (2 * p2_first_bound)
    preliminary_window = min(
        Fraction(1),
        moment_window,
        stretching_window,
        signal_window,
        p2_window,
    )
    palinstrophy_upper = palinstrophy + palinstrophy_first_bound * preliminary_window
    enstrophy_upper = enstrophy + enstrophy_first_bound * preliminary_window
    variation_constant = Fraction(1, 2) * (
        palinstrophy_first_bound * signal_second
        + enstrophy_first_bound
        * (2 * enstrophy + enstrophy_first_bound * preliminary_window)
        * stretching_second
    )
    remainder_constant = Fraction(1, 6) * (
        palinstrophy_upper * signal_third_bound + enstrophy_upper**2 * stretching_third_bound
    )
    coupled_remainder_constant = variation_constant + remainder_constant
    h_window = gamma_second / (4 * coupled_remainder_constant)
    admissible_window = min(preliminary_window, h_window)
    return TimeWeightedCertificate.model_validate(
        {
            "scale": scale,
            "moment_window": moment_window,
            "stretching_window": stretching_window,
            "signal_window": signal_window,
            "p2_window": p2_window,
            "preliminary_window": preliminary_window,
            "h_window": h_window,
            "admissible_window": admissible_window,
            "promoted_residence": promoted_residence,
            "parabolic_residence": 16 * promoted_residence,
            "improvement_factor": promoted_residence / b49.PROMOTED_RESIDENCE,
            "stretching_second": stretching_second,
            "signal_second": signal_second,
            "gamma_second": gamma_second,
            "stretching_third_bound": stretching_third_bound,
            "signal_third_bound": signal_third_bound,
            "palinstrophy_first_bound": palinstrophy_first_bound,
            "enstrophy_first_bound": enstrophy_first_bound,
            "coupled_remainder_constant": coupled_remainder_constant,
        }
    )


def _arbitrary_scalar() -> ExactField:
    base_mode = b46.OLD_BASE_POSITIVE[0]
    source = (123, 456, 0)
    target = (
        source[0] + base_mode[0],
        source[1] + base_mode[1],
        0,
    )
    field: ExactField = {}
    exact._set_hermitian_mode(
        field,
        source,
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, exact.ONE_GAUSSIAN),
    )
    exact._set_hermitian_mode(
        field,
        target,
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, exact.IMAGINARY_UNIT),
    )
    return field


def test_proof_records_time_weighted_wiener_four_theorem() -> None:
    proof = PROOF_PATH.read_text(encoding="utf-8")
    required = (
        "L^(-4)T=(1/2)<b,[H,A]b>",
        "W_4",
        "Fourier--Galerkin",
        "Fatou",
        "lambda=20",
        "S_*=10^(-27)",
        "1.6*10^(-26)",
        "500000/121",
        "fixed smooth 2D3C",
        "no centered-P1 theorem",
        "no continuation criterion",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof


def test_commutator_identity_is_exact_and_nontrivial() -> None:
    scalar = _arbitrary_scalar()
    heat_scalar = b49._normalized_heat(scalar)
    transported_scalar = b49._normalized_transport(scalar)
    commutator = moving._add(
        b49._normalized_heat(transported_scalar),
        moving._scale(b49._normalized_transport(heat_scalar), Fraction(-1)),
    )
    direct = jet._l2_inner(heat_scalar, transported_scalar)
    commutator_form = Fraction(1, 2) * jet._l2_inner(scalar, commutator)
    assert direct == commutator_form != 0


def test_commutator_word_bound_covers_arbitrary_source_modes() -> None:
    identity = (b49._word((0, 0), Fraction(1), 0, 0),)
    words = _commutator_words(identity)
    base = moving._scale(b46._shape_base(), Fraction(b46.STRENGTH))
    sources = ((123, 456, 0), (1000003, -777777, 0), (-918273, 456789, 0))
    for source in sources:
        source_weight = b49._shift_weight((source[0], source[1]))
        for mode, _ in b49.SIGNED_BASE:
            mode_3d = (mode[0], mode[1], 0)
            velocity = base[mode_3d]
            coupling = exact._gaussian_multiply(
                (Fraction(), Fraction(-1, b46.DILATION**2)),
                exact._vector_dot(velocity, exact._mode_vector(source)),
            )
            output = exact._add_modes(source, mode_3d)
            heat_gap = Fraction(
                exact._mode_squared(output) - exact._mode_squared(source),
                b46.DILATION**2,
            )
            actual = _gaussian_l1(exact._gaussian_scale(coupling, heat_gap))
            bound = sum(
                (
                    word.coefficient * source_weight**word.degree
                    for word in words
                    if word.shift == mode
                ),
                start=Fraction(),
            )
            assert actual <= bound


def test_nonzero_shift_commutator_word_bound_replays_actual_coefficients() -> None:
    delta: Shift = (314159, -271828)
    positive_word = b49._word(delta, Fraction(7, 5), 2, 1)
    commutator_words = _commutator_words((positive_word,))
    delta_weight = b49._shift_weight(delta)
    source_amplitude = (Fraction(3, 7), Fraction(-2, 9))
    source_amplitude_norm = _gaussian_l1(source_amplitude)
    base = moving._scale(b46._shape_base(), Fraction(b46.STRENGTH))
    mode, _ = b49.SIGNED_BASE[0]
    mode_3d = (mode[0], mode[1], 0)
    output_shift = (delta[0] + mode[0], delta[1] + mode[1])
    output_words = tuple(word for word in commutator_words if word.shift == output_shift)
    assert {word.degree - positive_word.degree for word in output_words} == {1, 2}

    delta_weights_are_essential = False
    sources = ((123, 456, 0), (1000003, -777777, 0), (-918273, 456789, 0))
    for source in sources:
        source_weight = b49._shift_weight((source[0], source[1]))
        intermediate = (source[0] + delta[0], source[1] + delta[1], 0)
        intermediate_amplitude = exact._gaussian_scale(
            source_amplitude,
            positive_word.coefficient * source_weight**positive_word.degree,
        )
        velocity = base[mode_3d]
        transport_coefficient = exact._gaussian_multiply(
            (Fraction(), Fraction(-1, b46.DILATION**2)),
            exact._vector_dot(velocity, exact._mode_vector(intermediate)),
        )
        output = exact._add_modes(intermediate, mode_3d)
        assert output == (
            source[0] + output_shift[0],
            source[1] + output_shift[1],
            0,
        )
        heat_gap = Fraction(
            exact._mode_squared(output) - exact._mode_squared(intermediate),
            b46.DILATION**2,
        )
        actual = _gaussian_l1(
            exact._gaussian_multiply(
                exact._gaussian_scale(transport_coefficient, heat_gap),
                intermediate_amplitude,
            )
        )
        bound = sum(
            (
                word.coefficient * source_weight**word.degree * source_amplitude_norm
                for word in output_words
            ),
            start=Fraction(),
        )
        bound_without_delta_weights = sum(
            (
                word.coefficient
                / delta_weight ** (word.degree - positive_word.degree)
                * source_weight**word.degree
                * source_amplitude_norm
                for word in output_words
            ),
            start=Fraction(),
        )
        assert 0 < actual <= bound
        delta_weights_are_essential |= actual > bound_without_delta_weights
    assert delta_weights_are_essential


def test_wiener_four_degree_ledger_and_growth_inputs_are_exact() -> None:
    assert INITIAL_WIENER_FOUR_PER_SCALE == 2217664
    assert UNIFORM_WIENER_FOUR_PER_SCALE == 4435328
    assert b47._operator_constant(4) == Fraction(
        316632449059533612876603798300,
        42199240299245633501974921,
    )
    jets = b49._jet_words()
    for order in range(4):
        for left_order in range(order + 1):
            right_order = order - left_order
            assert (
                max(word.degree for word in jets[left_order])
                + max(word.degree for word in _commutator_words(jets[right_order]))
                <= 2 * order + 2
            )
    assert 2 * 3 + 2 == 2 * MOMENT_ORDER
    with pytest.raises(ValueError, match="exceeds the available moment"):
        b49._paired_word_bound(b49._apply_heat(jets[3]), b49._apply_heat(jets[0]), MOMENT_ORDER)


@pytest.mark.parametrize("scale", (b48.REFERENCE_SCALE, CANDIDATE_SCALE))
def test_wiener_four_functional_caps_bound_full_vector_jets(scale: Rational) -> None:
    actual = b49._actual_functional_derivatives(scale)
    majorants = _majorants()
    y = scale**2
    comparisons = (
        (actual.energy, majorants.energy, 4),
        (actual.enstrophy, majorants.enstrophy, 4),
        (actual.stretching, majorants.stretching, 4),
        (actual.flux, majorants.flux, 4),
        (actual.signal, majorants.signal, 4),
        (actual.palinstrophy, majorants.palinstrophy, 2),
    )
    for actual_sequence, bound_sequence, count in comparisons:
        for order in range(count):
            assert abs(actual_sequence[order]) <= _poly_value(bound_sequence[order], y)


def test_candidate_certificate_has_exact_windows_and_promotion() -> None:
    certificate = _certificate(CANDIDATE_SCALE)
    assert certificate.scale == CANDIDATE_SCALE
    assert certificate.preliminary_window == certificate.signal_window
    assert certificate.admissible_window == certificate.h_window
    for window in (
        certificate.moment_window,
        certificate.stretching_window,
        certificate.signal_window,
        certificate.p2_window,
        certificate.h_window,
    ):
        assert window > PROMOTED_RESIDENCE
    assert float(certificate.moment_window) == pytest.approx(1.1933800231327594e-12)
    assert float(certificate.stretching_window) == pytest.approx(3.590032798270687e-19)
    assert float(certificate.signal_window) == pytest.approx(2.0651042955230863e-23)
    assert float(certificate.p2_window) == pytest.approx(8.024090247941501e-9)
    assert float(certificate.h_window) == pytest.approx(1.869553027930341e-27)
    assert certificate.promoted_residence == PROMOTED_RESIDENCE
    assert certificate.parabolic_residence == PARABOLIC_RESIDENCE
    assert certificate.improvement_factor == IMPROVEMENT_FACTOR


def test_coupled_remainder_keeps_every_launch_zero_and_positive_margin() -> None:
    certificate = _certificate(CANDIDATE_SCALE)
    actual = b49._actual_functional_derivatives(CANDIDATE_SCALE)
    launch_zeros = (Fraction(), Fraction())
    assert actual.stretching[:2] == launch_zeros
    assert actual.signal[:2] == launch_zeros
    assert actual.gamma[:2] == launch_zeros
    assert actual.stretching[2] == certificate.stretching_second
    assert actual.signal[2] == certificate.signal_second
    assert actual.gamma[2] == certificate.gamma_second
    lower_coefficient = (
        certificate.gamma_second / 2
        - certificate.coupled_remainder_constant * certificate.promoted_residence
    )
    assert lower_coefficient >= certificate.gamma_second / 4 > 0


def test_coupled_remainder_constant_is_the_exact_four_term_sum() -> None:
    certificate = _certificate(CANDIDATE_SCALE)
    actual = b49._actual_functional_derivatives(CANDIDATE_SCALE)
    palinstrophy_at_launch = actual.palinstrophy[0]
    enstrophy_at_launch = actual.enstrophy[0]
    palinstrophy_upper = (
        palinstrophy_at_launch
        + certificate.palinstrophy_first_bound * certificate.preliminary_window
    )
    enstrophy_upper = (
        enstrophy_at_launch + certificate.enstrophy_first_bound * certificate.preliminary_window
    )
    palinstrophy_variation = certificate.palinstrophy_first_bound * certificate.signal_second / 2
    enstrophy_variation = (
        certificate.enstrophy_first_bound
        * (
            2 * enstrophy_at_launch
            + certificate.enstrophy_first_bound * certificate.preliminary_window
        )
        * certificate.stretching_second
        / 2
    )
    signal_remainder = palinstrophy_upper * certificate.signal_third_bound / 6
    stretching_remainder = enstrophy_upper**2 * certificate.stretching_third_bound / 6
    terms = (
        palinstrophy_variation,
        enstrophy_variation,
        signal_remainder,
        stretching_remainder,
    )
    assert all(term > 0 for term in terms)
    reconstructed = sum(terms, start=Fraction())
    assert reconstructed == certificate.coupled_remainder_constant
    assert reconstructed - palinstrophy_variation != certificate.coupled_remainder_constant
    assert reconstructed - enstrophy_variation != certificate.coupled_remainder_constant


def test_candidate_preserves_graph_terminal_and_strict_p2_domain() -> None:
    b49.ScalarScaleInput.model_validate({"lambda_scale": CANDIDATE_SCALE})
    scalar = b46._scalar_field(CANDIDATE_SCALE)
    assert set(scalar) == set(b46._scalar_field(b48.REFERENCE_SCALE))
    jets = b49._scalar_expanded_word_jets(CANDIDATE_SCALE)
    for order in range(3):
        assert jets[order].get(b46.TERMINAL, exact.ZERO_VECTOR) == exact.ZERO_VECTOR
    expected = b46._scaled_gaussian(
        b46.TERMINAL_THIRD_JET,
        CANDIDATE_SCALE / (b48.REFERENCE_SCALE * b46.DILATION**6),
    )
    assert jets[3][b46.TERMINAL][2] == expected != exact.ZERO_GAUSSIAN
    contributions = b49._terminal_word_contributions(CANDIDATE_SCALE)
    assert len(contributions) == 6
    assert b49._sum_gaussians(contributions) == expected
    assert b49._actual_functional_derivatives(CANDIDATE_SCALE).p2_margin[0] > 0


def test_certificate_rejects_invalid_scale_and_promotion() -> None:
    with pytest.raises(ValueError, match="positive"):
        _certificate(Fraction())
    with pytest.raises(ValidationError, match="promoted residence"):
        _certificate(CANDIDATE_SCALE, Fraction(1))


def test_wiener_four_claim_remains_architecture_specific() -> None:
    def normalized_heat_palinstrophy_third(mode_size: PositiveModeSize) -> Rational:
        weight = Fraction(1 + mode_size)
        heat_eigenvalue = Fraction(mode_size**2)
        coefficient = weight**-4
        return 16 * heat_eigenvalue**5 * coefficient**2

    assert normalized_heat_palinstrophy_third(100) > 50 * normalized_heat_palinstrophy_third(10)
