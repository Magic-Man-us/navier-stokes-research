from __future__ import annotations

from enum import StrEnum
from fractions import Fraction
from functools import cache
from pathlib import Path

import test_arbitrary_local_weight_common_fiber_obstruction as b23
import test_finite_support_clean_edge_obstruction as exact
import test_lie_bracket_endpoint_observability as lie
import test_moving_normal_residual_sign_obstruction as moving
import test_parabolic_clock_heat_correction_absorption as b26
import test_weighted_normal_residual_monomial_obstruction as weighted
from pydantic import BaseModel, ConfigDict

type ExactField = exact.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "nonlinear-annular-heat-perturbation-frontier.md"
)
BASE_SHELL_CUTOFF = 21
EXPECTED_HIGH_SHELLS = frozenset({24, 25, 26, 29, 30, 33, 34, 35, 38, 46, 49})
EXPECTED_HIGH_PAIRING = Fraction(
    1_331_487_386_163_356_112_197_071_939_840_000,
    6_478_882_259_436_382_570_707_933,
)


class GeneratedHighPacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    norm: Fraction
    stretching: Fraction
    dissipation: Fraction
    crossing: Fraction
    amplitude_rate: Fraction
    tangent_gradient: ExactField
    theta_velocity: ExactField
    tangent_gradient_rate: ExactField
    theta_velocity_rate: ExactField
    high_tangent_gradient_rate: ExactField
    high_theta_velocity_rate: ExactField
    high_pairing: Fraction
    high_signed_modes: int
    translation_determinant: Fraction
    sphere_connection_is_low: bool
    fixed_horizontal_projection_is_low: bool


class StabilityLedger(BaseModel):
    model_config = ConfigDict(frozen=True)

    heat_ratio: Fraction
    coherence: Fraction
    relative_error: Fraction
    numerator: Fraction
    denominator: Fraction
    quotient_bound: Fraction
    strict_condition_margin: Fraction


class OneModeDuhamelLedger(BaseModel):
    model_config = ConfigDict(frozen=True)

    frequency: int
    heat_rate: int
    window_constant: Fraction
    window: Fraction
    forcing_endpoint: Fraction
    duhamel_endpoint: Fraction
    response_linf: Fraction
    response_l2_squared: Fraction


class ParaproductInteraction(StrEnum):
    LOW_HIGH = "low-high"
    HIGH_LOW = "high-low"
    HIGH_HIGH = "high-high"


class DyadicParaproductTerm(BaseModel):
    model_config = ConfigDict(frozen=True)

    interaction: ParaproductInteraction
    advecting_frequency: int
    differentiated_frequency: int
    output_frequency: int
    heat_rate: int
    derivative_to_heat_ratio: Fraction
    covered_by_scalar_transport_ratio: bool
    requires_cutoff_uniform_besov_bound: bool
    requires_reconstruction_guard_band: bool


def _high(field: ExactField, shell_cutoff: int) -> ExactField:
    return {
        mode: coefficient
        for mode, coefficient in field.items()
        if exact._mode_squared(mode) > shell_cutoff
    }


def _stability_ledger(
    heat_ratio: Fraction,
    coherence: Fraction,
    relative_error: Fraction,
) -> StabilityLedger:
    numerator = heat_ratio + coherence * (3 * relative_error + relative_error * relative_error)
    denominator = 1 - coherence * relative_error
    return StabilityLedger(
        heat_ratio=heat_ratio,
        coherence=coherence,
        relative_error=relative_error,
        numerator=numerator,
        denominator=denominator,
        quotient_bound=numerator / denominator,
        strict_condition_margin=(
            1 - heat_ratio - coherence * (4 * relative_error + relative_error * relative_error)
        ),
    )


def _single_mode_resolvent_gain(
    frequency: int,
    target_order: int,
    forcing_order: int,
) -> Fraction:
    forcing_coefficient = Fraction(1, frequency**forcing_order)
    response_coefficient = forcing_coefficient / frequency**2
    return Fraction(frequency**target_order) * response_coefficient


def _one_mode_duhamel_ledger(
    frequency: int,
    window_constant: Fraction,
) -> OneModeDuhamelLedger:
    heat_rate = frequency**2
    window = window_constant / heat_rate

    # Forcing f(s)=1+K^2 s is the integrating-factor derivative of the exact
    # response d(s)=s, so the Duhamel integral is evaluated without quadrature.
    duhamel_endpoint = window
    return OneModeDuhamelLedger(
        frequency=frequency,
        heat_rate=heat_rate,
        window_constant=window_constant,
        window=window,
        forcing_endpoint=1 + heat_rate * window,
        duhamel_endpoint=duhamel_endpoint,
        response_linf=duhamel_endpoint,
        response_l2_squared=window**3 / 3,
    )


def _dyadic_paraproduct_ledger(
    low_frequency: int,
    high_frequency: int,
) -> tuple[DyadicParaproductTerm, ...]:
    heat_rate = high_frequency**2
    shared = {
        "output_frequency": high_frequency,
        "heat_rate": heat_rate,
        "requires_cutoff_uniform_besov_bound": True,
        "requires_reconstruction_guard_band": True,
    }
    return (
        DyadicParaproductTerm.model_validate(
            {
                **shared,
                "interaction": ParaproductInteraction.LOW_HIGH,
                "advecting_frequency": low_frequency,
                "differentiated_frequency": high_frequency,
                "derivative_to_heat_ratio": Fraction(high_frequency, heat_rate),
                "covered_by_scalar_transport_ratio": True,
            }
        ),
        DyadicParaproductTerm.model_validate(
            {
                **shared,
                "interaction": ParaproductInteraction.HIGH_LOW,
                "advecting_frequency": high_frequency,
                "differentiated_frequency": low_frequency,
                "derivative_to_heat_ratio": Fraction(low_frequency, heat_rate),
                "covered_by_scalar_transport_ratio": False,
            }
        ),
        DyadicParaproductTerm.model_validate(
            {
                **shared,
                "interaction": ParaproductInteraction.HIGH_HIGH,
                "advecting_frequency": high_frequency,
                "differentiated_frequency": high_frequency,
                "derivative_to_heat_ratio": Fraction(high_frequency, heat_rate),
                "covered_by_scalar_transport_ratio": False,
            }
        ),
    )


@cache
def _generated_high_packet(shape_key: str = "base") -> GeneratedHighPacket:
    base_shape = b23._build("exclude_nonnegative_1")
    dilation = 1 if shape_key == "base" else 2
    shape = base_shape if dilation == 1 else moving._dilate(base_shape, dilation)

    norm = moving._inner(shape, shape)
    nonlinear = exact._nonlinear(shape)
    lambda_shape = moving._lambda(shape)
    stretching = moving._inner(shape, nonlinear)
    dissipation = moving._inner(shape, lambda_shape)
    stretching_gradient = moving._stretching_gradient(shape)
    tangent_gradient = moving._add(
        moving._scale(stretching_gradient, norm / stretching),
        moving._scale(lambda_shape, -2 * norm / dissipation),
        moving._scale(shape, Fraction(-1)),
    )
    direction_z = moving._add(
        moving._scale(nonlinear, norm / stretching),
        moving._scale(lambda_shape, -norm / dissipation),
    )
    theta_velocity = moving._add(
        moving._scale(nonlinear, dissipation / stretching),
        moving._scale(lambda_shape, Fraction(-1)),
    )
    crossing = moving._inner(tangent_gradient, direction_z) / norm
    amplitude_rate = 3 * dissipation * crossing / norm

    stretching_rate = moving._stretching_derivative(shape, theta_velocity)
    dissipation_rate = 2 * moving._inner(theta_velocity, lambda_shape)
    stretching_gradient_rate = moving._stretching_gradient_derivative(shape, theta_velocity)
    ambient_tangent_gradient_rate = moving._add(
        moving._scale(stretching_gradient_rate, norm / stretching),
        moving._scale(
            stretching_gradient,
            -norm * stretching_rate / stretching**2,
        ),
        moving._scale(moving._lambda(theta_velocity), -2 * norm / dissipation),
        moving._scale(
            lambda_shape,
            2 * norm * dissipation_rate / dissipation**2,
        ),
        moving._scale(theta_velocity, Fraction(-1)),
    )
    tangent_gradient_rate = weighted._bar_tangent_projection(
        shape,
        norm,
        ambient_tangent_gradient_rate,
    )

    nonlinear_rate = exact._linearized_nonlinear(shape, theta_velocity)
    nonlinear_coefficient_rate = (
        dissipation_rate / stretching
        - dissipation * stretching_rate / stretching**2
        + amplitude_rate * dissipation / (3 * stretching)
    )
    ambient_theta_velocity_rate = moving._add(
        moving._scale(moving._lambda(theta_velocity), Fraction(-1)),
        moving._scale(nonlinear, nonlinear_coefficient_rate),
        moving._scale(nonlinear_rate, dissipation / stretching),
        moving._scale(
            shape,
            -amplitude_rate * dissipation / (3 * norm),
        ),
    )
    theta_velocity_rate = weighted._bar_tangent_projection(
        shape,
        norm,
        ambient_theta_velocity_rate,
    )

    shell_cutoff = dilation**2 * BASE_SHELL_CUTOFF
    high_tangent_gradient_rate = _high(tangent_gradient_rate, shell_cutoff)
    high_theta_velocity_rate = _high(theta_velocity_rate, shell_cutoff)
    translations = lie._translation_directions(shape)
    horizontal_velocity_rate = lie._horizontal_projection(theta_velocity_rate, translations)

    return GeneratedHighPacket(
        norm=norm,
        stretching=stretching,
        dissipation=dissipation,
        crossing=crossing,
        amplitude_rate=amplitude_rate,
        tangent_gradient=tangent_gradient,
        theta_velocity=theta_velocity,
        tangent_gradient_rate=tangent_gradient_rate,
        theta_velocity_rate=theta_velocity_rate,
        high_tangent_gradient_rate=high_tangent_gradient_rate,
        high_theta_velocity_rate=high_theta_velocity_rate,
        high_pairing=(moving._inner(high_tangent_gradient_rate, high_theta_velocity_rate) / norm),
        high_signed_modes=len(high_tangent_gradient_rate),
        translation_determinant=lie._determinant(lie._gram(translations)),
        sphere_connection_is_low=(
            _high(ambient_tangent_gradient_rate, shell_cutoff) == high_tangent_gradient_rate
            and _high(ambient_theta_velocity_rate, shell_cutoff) == high_theta_velocity_rate
        ),
        fixed_horizontal_projection_is_low=(
            _high(horizontal_velocity_rate, shell_cutoff) == high_theta_velocity_rate
        ),
    )


def test_conditional_absorption_constants_and_strict_condition_are_exact() -> None:
    heat_tail = Fraction(4, 5)
    heat_ratio_squared = Fraction(1, 6) / (1 - heat_tail)
    heat_ratio_upper = Fraction(19, 20)
    assert heat_ratio_squared == Fraction(5, 6) < heat_ratio_upper**2 < 1

    ledger = _stability_ledger(
        heat_ratio=heat_ratio_upper,
        coherence=Fraction(1),
        relative_error=Fraction(1, 100),
    )
    assert ledger.numerator == Fraction(9801, 10_000)
    assert ledger.denominator == Fraction(99, 100)
    assert ledger.quotient_bound == Fraction(99, 100) < 1
    assert ledger.strict_condition_margin == Fraction(99, 10_000) > 0
    assert (ledger.quotient_bound < 1) == (ledger.strict_condition_margin > 0)


def test_raw_heat_history_has_exact_finite_window_comparison() -> None:
    measures = (
        (b26.SpectralAtom(rate=1, mass=Fraction(5, 3)),),
        (
            b26.SpectralAtom(rate=1, mass=Fraction(2)),
            b26.SpectralAtom(rate=3, mass=Fraction(5, 7)),
        ),
        (
            b26.SpectralAtom(rate=2, mass=Fraction(7, 5)),
            b26.SpectralAtom(rate=5, mass=Fraction(11, 9)),
            b26.SpectralAtom(rate=9, mass=Fraction(13, 8)),
        ),
    )
    for decay_base in (Fraction(1, 2), Fraction(3, 5), Fraction(9, 10)):
        for measure in measures:
            raw_measure = tuple(
                b26.SpectralAtom(rate=2 * atom.rate, mass=atom.mass) for atom in measure
            )
            signal_squared = b26._l2_squared(measure, decay_base)
            twice_window_signal_squared = b26._l2_squared(
                measure,
                decay_base**2,
            )
            raw_squared = b26._l2_squared(raw_measure, decay_base)
            assert raw_squared == twice_window_signal_squared / 2
            assert signal_squared / 2 <= raw_squared <= signal_squared


def test_resolvent_gains_distinguish_first_zero_and_same_order_terms() -> None:
    for frequency in (2, 5, 17):
        first_order = _single_mode_resolvent_gain(frequency, 3, 2)
        zero_order = _single_mode_resolvent_gain(frequency, 3, 3)
        same_order = _single_mode_resolvent_gain(frequency, 3, 1)
        assert first_order == Fraction(1, frequency)
        assert zero_order == Fraction(1, frequency**2)
        assert same_order == 1

    for numerator in (1, 2, 3):
        sigma = Fraction(numerator, 4)
        linf_decay_power = 1 + sigma
        l2_decay_power = linf_decay_power + 1
        assert linf_decay_power == Fraction(4 + numerator, 4)
        assert l2_decay_power == Fraction(8 + numerator, 4)


def test_literal_one_mode_duhamel_integral_has_exact_window_norms() -> None:
    window_constant = Fraction(3, 2)
    for frequency in (2, 5, 17):
        ledger = _one_mode_duhamel_ledger(frequency, window_constant)
        assert ledger.window == window_constant / frequency**2
        assert ledger.forcing_endpoint == 1 + window_constant

        for numerator in range(4):
            time = numerator * ledger.window / 3
            response = time
            forcing = 1 + ledger.heat_rate * time
            assert 1 + ledger.heat_rate * response == forcing

        assert ledger.duhamel_endpoint == ledger.window
        assert ledger.response_linf == window_constant / frequency**2
        assert frequency**2 * ledger.response_linf == window_constant
        assert ledger.response_l2_squared == ledger.window**3 / 3
        assert frequency**6 * ledger.response_l2_squared == window_constant**3 / 3
        assert ledger.response_l2_squared == ledger.response_linf**2 * ledger.window / 3


def test_dyadic_paraproduct_ledger_separates_all_three_interactions() -> None:
    low_frequency = 3
    high_frequency = 12
    ledger = _dyadic_paraproduct_ledger(low_frequency, high_frequency)
    by_interaction = {term.interaction: term for term in ledger}

    assert set(by_interaction) == set(ParaproductInteraction)
    assert by_interaction[ParaproductInteraction.LOW_HIGH].derivative_to_heat_ratio == Fraction(
        1, high_frequency
    )
    assert by_interaction[ParaproductInteraction.HIGH_LOW].derivative_to_heat_ratio == Fraction(
        low_frequency, high_frequency**2
    )
    assert by_interaction[ParaproductInteraction.HIGH_HIGH].derivative_to_heat_ratio == Fraction(
        1, high_frequency
    )
    assert {term.interaction for term in ledger if term.covered_by_scalar_transport_ratio} == {
        ParaproductInteraction.LOW_HIGH
    }
    assert all(term.requires_cutoff_uniform_besov_bound for term in ledger)
    assert all(term.requires_reconstruction_guard_band for term in ledger)


def test_b23_state_generates_an_exact_high_correction_from_zero_signal() -> None:
    packet = _generated_high_packet()
    assert (packet.norm, packet.stretching, packet.dissipation) == (
        Fraction(13_600),
        Fraction(6_052),
        Fraction(63_200),
    )
    assert packet.translation_determinant > 0
    assert all(
        exact._mode_squared(mode) <= BASE_SHELL_CUTOFF
        for field in (packet.tangent_gradient, packet.theta_velocity)
        for mode in field
    )
    assert set(packet.high_tangent_gradient_rate) == set(packet.high_theta_velocity_rate)
    assert packet.high_signed_modes == 26
    assert {
        exact._mode_squared(mode) for mode in packet.high_tangent_gradient_rate
    } == EXPECTED_HIGH_SHELLS
    assert packet.high_pairing == EXPECTED_HIGH_PAIRING > 0
    assert packet.sphere_connection_is_low
    assert packet.fixed_horizontal_projection_is_low


def test_critical_dilation_transports_the_generated_block_and_scales_pairing() -> None:
    packet = _generated_high_packet()
    dilated = _generated_high_packet("dilated")
    dilation = 2

    assert dilated.norm == packet.norm
    assert dilated.stretching == packet.stretching
    assert dilated.dissipation == dilation**2 * packet.dissipation
    assert dilated.crossing == packet.crossing
    assert dilated.amplitude_rate == dilation**2 * packet.amplitude_rate
    assert dilated.tangent_gradient == moving._dilate(packet.tangent_gradient, dilation)
    assert dilated.theta_velocity == moving._scale(
        moving._dilate(packet.theta_velocity, dilation),
        Fraction(dilation**2),
    )
    assert dilated.tangent_gradient_rate == moving._scale(
        moving._dilate(packet.tangent_gradient_rate, dilation),
        Fraction(dilation**2),
    )
    assert dilated.theta_velocity_rate == moving._scale(
        moving._dilate(packet.theta_velocity_rate, dilation),
        Fraction(dilation**4),
    )
    assert dilated.high_signed_modes == packet.high_signed_modes == 26
    assert dilated.high_pairing == dilation**6 * packet.high_pairing


def test_escape_time_window_is_aligned_but_only_super_high_modes_are_perturbative() -> None:
    for reciprocal_gap in (2, 3, 4):
        norm = Fraction(11, 3)
        cutoff_constant = Fraction(7, 5)
        lifespan_constant = Fraction(4, 3)
        upper_frequency = cutoff_constant * norm**reciprocal_gap
        half_lifespan = (lifespan_constant / norm) ** (2 * reciprocal_gap) / 2
        assert upper_frequency**2 * half_lifespan == (
            cutoff_constant**2 * lifespan_constant ** (2 * reciprocal_gap) / 2
        )

        amplification_root = Fraction(5, 2)
        amplification = amplification_root**reciprocal_gap
        super_high_frequency = amplification * norm**reciprocal_gap
        assert super_high_frequency == (amplification_root * norm) ** reciprocal_gap
        paraproduct_ratio = norm / (amplification_root * norm)
        assert paraproduct_ratio == 1 / amplification_root


def test_proof_records_hypotheses_constants_exact_certificate_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "rho(c)=1/sqrt(6(1-exp(-2c)))",
        "C_c=exp(4c)/sqrt(c)",
        "C_c(4 eta_K+eta_K^2)<1-rho(c)",
        "H^(3+sigma)",
        "same-order covector defect",
        "g_K=Delta_K h(theta_0)=g_K^p+ell_K",
        "[1/sqrt(2)-C_c(2 eta_K+eta_K^2)]||m_0||_L2",
        "26 signed modes",
        str(EXPECTED_HIGH_PAIRING.numerator),
        str(EXPECTED_HIGH_PAIRING.denominator),
        "fixed translation projector",
        "sphere connection",
        "escape-time-parabolic-window-alignment.md",
        "integral_0^s exp(-K^2(s-r))(1+K^2r)dr=s",
        "low--high",
        "high--low",
        "high--high",
        "does not replace (20)",
        "cutoff-uniform Besov",
        "reconstruction and guard-band estimates",
        "source-to-signal",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
