from __future__ import annotations

from fractions import Fraction
from itertools import pairwise
from math import factorial
from pathlib import Path

from pydantic import BaseModel, ConfigDict

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "parabolic-clock-heat-correction-absorption.md"
)
BASE_DISSIPATION = Fraction(19, 18)
DYADIC_SYMBOL_LOWER_BOUND = Fraction(8, 9)


class SpectralAtom(BaseModel):
    model_config = ConfigDict(frozen=True)

    rate: int
    mass: Fraction


class BoundaryLayerPacket(BaseModel):
    model_config = ConfigDict(frozen=True)

    frequency: int
    high_amplitude: Fraction
    dissipation: Fraction
    full_residual_squared: Fraction
    principal_residual_squared: Fraction
    principal_gramian: Fraction
    corrected_signal_l2_squared: Fraction
    raw_signal_l2_squared: Fraction
    correction_l2_squared: Fraction
    unweighted_covector_jet_l2_squared: Fraction
    critical_weighted_covector_jet_l2_squared: Fraction


class DyadicWeightCertificate(BaseModel):
    model_config = ConfigDict(frozen=True)

    frequency: int
    parabolic_rate: int
    interval_left: Fraction
    interval_right: Fraction
    weight_mass_upper: Fraction
    reciprocal_mass_lower: Fraction


def _integrated_monomial(power: int, decay_base: Fraction | None) -> Fraction:
    assert power > 0
    if decay_base is None:
        return Fraction(1, power)
    return (1 - decay_base**power) / power


def _l2_squared(
    terms: tuple[SpectralAtom, ...],
    decay_base: Fraction | None = None,
) -> Fraction:
    return sum(
        (
            left.mass * right.mass * _integrated_monomial(left.rate + right.rate, decay_base)
            for left in terms
            for right in terms
        ),
        start=Fraction(0),
    )


def _correction_terms(measure: tuple[SpectralAtom, ...]) -> tuple[SpectralAtom, ...]:
    return tuple(
        atom
        for source in measure
        for atom in (
            SpectralAtom(rate=2 * source.rate, mass=source.mass),
            SpectralAtom(rate=source.rate, mass=-source.mass),
        )
    )


def _correction_kernel(left_rate: Fraction, right_rate: Fraction) -> Fraction:
    return (
        Fraction(3, 2) / (left_rate + right_rate)
        - 1 / (left_rate + 2 * right_rate)
        - 1 / (2 * left_rate + right_rate)
    )


def _boundary_layer_packet(frequency: int) -> BoundaryLayerPacket:
    alpha = Fraction(2 * frequency**4 - 1, 2 * frequency**4 + 1)
    high_amplitude = Fraction(2 * frequency, 2 * frequency**4 + 1)
    dissipation = alpha**2 * BASE_DISSIPATION + 2 * frequency**4 * high_amplitude**2
    full_residual_squared = (
        2 * frequency**2 * high_amplitude**2 * (1 + 2 * frequency**2 / dissipation) ** 2
    )
    principal_residual_squared = 8 * frequency**6 * high_amplitude**2 / dissipation**2
    principal_gramian = frequency**4 * high_amplitude**2
    corrected_signal_l2_squared = 8 * frequency**10 * high_amplitude**4 / dissipation**2
    raw_signal_l2_squared = 4 * frequency**10 * high_amplitude**4 / dissipation**2
    correction_l2_squared = Fraction(4, 3) * frequency**10 * high_amplitude**4 / dissipation**2
    covector_jet_amplitude_squared = 8 * frequency**10 * high_amplitude**2 / dissipation**2
    unweighted_covector_jet_l2_squared = covector_jet_amplitude_squared / (2 * frequency**2)
    critical_weighted_covector_jet_l2_squared = (
        covector_jet_amplitude_squared / (2 * frequency**2) ** 2
    )
    return BoundaryLayerPacket(
        frequency=frequency,
        high_amplitude=high_amplitude,
        dissipation=dissipation,
        full_residual_squared=full_residual_squared,
        principal_residual_squared=principal_residual_squared,
        principal_gramian=principal_gramian,
        corrected_signal_l2_squared=corrected_signal_l2_squared,
        raw_signal_l2_squared=raw_signal_l2_squared,
        correction_l2_squared=correction_l2_squared,
        unweighted_covector_jet_l2_squared=unweighted_covector_jet_l2_squared,
        critical_weighted_covector_jet_l2_squared=(critical_weighted_covector_jet_l2_squared),
    )


def _dyadic_weight_certificate(
    packet: BoundaryLayerPacket,
    uniform_budget: Fraction,
) -> DyadicWeightCertificate:
    parabolic_rate = packet.frequency**2
    interval_left = Fraction(1, 2 * parabolic_rate)
    interval_right = Fraction(1, parabolic_rate)
    weight_mass_upper = 8 * uniform_budget / (DYADIC_SYMBOL_LOWER_BOUND * parabolic_rate**2)
    interval_length = interval_right - interval_left
    reciprocal_mass_lower = interval_length**2 / weight_mass_upper
    return DyadicWeightCertificate(
        frequency=packet.frequency,
        parabolic_rate=parabolic_rate,
        interval_left=interval_left,
        interval_right=interval_right,
        weight_mass_upper=weight_mass_upper,
        reciprocal_mass_lower=reciprocal_mass_lower,
    )


def test_viscous_clock_and_shape_generator_are_exact() -> None:
    for viscosity, dissipation in (
        (Fraction(1, 100), Fraction(19, 18)),
        (Fraction(7, 13), Fraction(31, 5)),
    ):
        tau_physical_rate = Fraction(2, 3) * viscosity * dissipation
        theta_tau_rate = Fraction(3, 2) / dissipation
        assert tau_physical_rate * theta_tau_rate == viscosity

    for y_value, stretching, dissipation in (
        (Fraction(0), Fraction(1, 216), Fraction(19, 18)),
        (Fraction(5, 7), Fraction(11, 9), Fraction(13, 4)),
        (Fraction(-8, 3), Fraction(17, 5), Fraction(23, 6)),
    ):
        tau_nonlinear = y_value / (2 * stretching) + Fraction(3, 2) / stretching
        tau_shape = -y_value / 2
        tau_diffusion = -Fraction(3, 2) / dissipation
        theta_factor = Fraction(2, 3) * dissipation
        assert theta_factor * tau_nonlinear == (y_value + 3) * dissipation / (3 * stretching)
        assert theta_factor * tau_shape == -y_value * dissipation / 3
        assert theta_factor * tau_diffusion == -1


def test_spectral_kernel_gap_is_an_exact_square() -> None:
    for left_rate, right_rate in (
        (Fraction(1), Fraction(1)),
        (Fraction(1), Fraction(3)),
        (Fraction(2), Fraction(11)),
        (Fraction(17, 5), Fraction(29, 7)),
    ):
        kernel_gap = Fraction(1, 6) / (left_rate + right_rate) - _correction_kernel(
            left_rate,
            right_rate,
        )
        expected_gap = (left_rate - right_rate) ** 2 / (
            3
            * (left_rate + right_rate)
            * (left_rate + 2 * right_rate)
            * (2 * left_rate + right_rate)
        )
        assert kernel_gap == expected_gap >= 0


def test_independent_discrete_spectral_sums_obey_sharp_infinite_time_bound() -> None:
    measures = (
        (SpectralAtom(rate=1, mass=Fraction(5, 3)),),
        (
            SpectralAtom(rate=1, mass=Fraction(2)),
            SpectralAtom(rate=3, mass=Fraction(5, 7)),
        ),
        (
            SpectralAtom(rate=2, mass=Fraction(7, 5)),
            SpectralAtom(rate=5, mass=Fraction(11, 9)),
            SpectralAtom(rate=9, mass=Fraction(13, 8)),
        ),
    )
    for measure in measures:
        signal_squared = _l2_squared(measure)
        correction_squared = _l2_squared(_correction_terms(measure))
        assert 6 * correction_squared <= signal_squared

    single_signal = _l2_squared(measures[0])
    single_correction = _l2_squared(_correction_terms(measures[0]))
    assert 6 * single_correction == single_signal
    assert 6 * _l2_squared(_correction_terms(measures[1])) < _l2_squared(measures[1])


def test_finite_window_bound_and_absorption_threshold_are_exact() -> None:
    measures = (
        (
            Fraction(9, 10),
            (
                SpectralAtom(rate=1, mass=Fraction(4, 3)),
                SpectralAtom(rate=4, mass=Fraction(7, 6)),
            ),
        ),
        (
            Fraction(3, 4),
            (
                SpectralAtom(rate=2, mass=Fraction(5, 2)),
                SpectralAtom(rate=5, mass=Fraction(3, 7)),
                SpectralAtom(rate=8, mass=Fraction(11, 10)),
            ),
        ),
        (
            Fraction(1, 2),
            (
                SpectralAtom(rate=3, mass=Fraction(2, 5)),
                SpectralAtom(rate=7, mass=Fraction(9, 4)),
            ),
        ),
    )
    for decay_base, measure in measures:
        minimum_rate = min(atom.rate for atom in measure)
        signal_squared = _l2_squared(measure, decay_base)
        correction_squared = _l2_squared(_correction_terms(measure), decay_base)
        heat_tail = decay_base ** (2 * minimum_rate)
        assert heat_tail < Fraction(5, 6)
        assert 6 * (1 - heat_tail) * correction_squared <= signal_squared
        assert correction_squared < signal_squared


def test_b25_pair_has_exact_boundary_layer_constants_and_critical_weight() -> None:
    packets = tuple(_boundary_layer_packet(frequency) for frequency in (8, 32, 128))
    for packet in packets:
        assert packet.correction_l2_squared * 6 == packet.corrected_signal_l2_squared
        assert packet.raw_signal_l2_squared * 2 == packet.corrected_signal_l2_squared
        assert (
            packet.principal_residual_squared * packet.principal_gramian
            == packet.corrected_signal_l2_squared
        )
        assert (
            packet.unweighted_covector_jet_l2_squared
            == 4 * packet.frequency**8 * packet.high_amplitude**2 / packet.dissipation**2
        )
        assert (
            packet.critical_weighted_covector_jet_l2_squared
            == 2 * packet.frequency**6 * packet.high_amplitude**2 / packet.dissipation**2
        )

    last = packets[-1]
    assert abs(last.full_residual_squared - Fraction(8, 1) / BASE_DISSIPATION**2) < Fraction(
        1,
        100,
    )
    assert abs(
        last.frequency**2 * last.corrected_signal_l2_squared - Fraction(8, 1) / BASE_DISSIPATION**2
    ) < Fraction(1, 100)
    assert abs(
        last.frequency**2 * last.correction_l2_squared - Fraction(4, 3) / BASE_DISSIPATION**2
    ) < Fraction(1, 100)
    assert abs(last.frequency**2 * last.principal_gramian - 1) < Fraction(1, 100)
    assert abs(
        last.critical_weighted_covector_jet_l2_squared - Fraction(2, 1) / BASE_DISSIPATION**2
    ) < Fraction(1, 100)

    for weight_exponent in (0, 1, 2):
        weighted_integrals = tuple(
            8
            * packet.frequency**10
            * packet.high_amplitude**2
            / packet.dissipation**2
            * factorial(weight_exponent)
            / (2 * packet.frequency**2) ** (weight_exponent + 1)
            for packet in packets
        )
        scaling_power = 2 * weight_exponent - 2
        rescaled = tuple(
            value * packet.frequency**scaling_power
            for packet, value in zip(packets, weighted_integrals, strict=True)
        )
        expected_limit = (
            Fraction(2 ** (2 - weight_exponent) * factorial(weight_exponent), 1)
            / BASE_DISSIPATION**2
        )
        assert abs(rescaled[-1] - expected_limit) < Fraction(1, 100)


def test_every_fixed_scalar_weight_has_the_exact_dyadic_reciprocal_obstruction() -> None:
    frequencies = (4, 8, 16, 32, 64, 128, 256)
    packets = tuple(_boundary_layer_packet(frequency) for frequency in frequencies)
    uniform_budget = Fraction(7, 5)
    certificates = tuple(_dyadic_weight_certificate(packet, uniform_budget) for packet in packets)

    for packet, certificate in zip(packets, certificates, strict=True):
        exact_symbol_coefficient = (
            8 * packet.frequency**6 * packet.high_amplitude**2 / packet.dissipation**2
        )
        assert exact_symbol_coefficient >= DYADIC_SYMBOL_LOWER_BOUND
        assert certificate.interval_right - certificate.interval_left == Fraction(
            1,
            2 * certificate.parabolic_rate,
        )
        assert (
            certificate.weight_mass_upper * certificate.parabolic_rate**2
            == 8 * uniform_budget / DYADIC_SYMBOL_LOWER_BOUND
        )
        assert certificate.reciprocal_mass_lower == 1 / (36 * uniform_budget)

    for lower_frequency, upper_frequency in pairwise(certificates):
        assert upper_frequency.parabolic_rate == 4 * lower_frequency.parabolic_rate
        assert upper_frequency.interval_right < lower_frequency.interval_left


def test_heat_tail_and_sobolev_cutoff_scalings_are_exact() -> None:
    energy_atoms = (
        SpectralAtom(rate=4, mass=Fraction(5, 7)),
        SpectralAtom(rate=7, mass=Fraction(11, 13)),
        SpectralAtom(rate=12, mass=Fraction(17, 19)),
    )
    decay_base = Fraction(3, 4)
    minimum_rate = min(atom.rate for atom in energy_atoms)
    initial_energy = sum((atom.mass for atom in energy_atoms), start=Fraction(0))
    delayed_energy = sum(
        (atom.mass * decay_base ** (2 * atom.rate) for atom in energy_atoms),
        start=Fraction(0),
    )
    assert delayed_energy <= decay_base ** (2 * minimum_rate) * initial_energy

    for parabolic_age, square_root_age, cutoff_multiplier in (
        (Fraction(1, 4), Fraction(1, 2), Fraction(3)),
        (Fraction(4, 9), Fraction(2, 3), Fraction(5, 2)),
    ):
        assert square_root_age**2 == parabolic_age
        cutoff = cutoff_multiplier / square_root_age
        assert parabolic_age**-1 * cutoff**-2 == cutoff_multiplier**-2


def test_proof_states_conditional_scope_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "theta=nu(t-t_0)",
        "1/sqrt(6(1-exp(-2K^2T)))",
        "K^2T>(1/2)log(6/5)",
        "alpha>=1",
        "alpha<1",
        "fixed positive measurable scalar weight",
        "1/(36C)",
        "K=M/sqrt(delta)",
        "nonlinear high-symbol perturbation",
        "does not prove regularity",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
