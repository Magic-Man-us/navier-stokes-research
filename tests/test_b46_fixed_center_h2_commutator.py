from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_b46_genuinely_3d_sign_reversal_neighborhood as b53
import test_balanced_multiseed_second_jet_obstruction as b42
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ExactField = exact.ExactField
type IntegerVector = tuple[int, int, int]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b46-fixed-center-h2-commutator.md"
AMPLITUDE = Fraction(1)
EXPECTED_SUPPORT_COUNT = 22
EXPECTED_MIXED_SUPPORT_COUNT = 40
LATTICE_CONSTANT = 582_583
NONLINEAR_CONSTANT = Fraction(5 * LATTICE_CONSTANT, 2)
BOOTSTRAP_THRESHOLD = Fraction(1, 4 * NONLINEAR_CONSTANT)
EXPECTED_LAUNCH_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "8f598daaecb559765549017b834f1999d1d09b905d4faee19f36fd7af6c048d4",
    "79cae7dab727feb4e6ae0426e5fdbd53a0befe33c5ab191b0cdff25b1512181c",
    "af27dd4cb450f96aeaed4f8137dc5fed70fce84fc1a7b2f00de448f4bd9bbcd2",
    "dd25d399b6f76727ef4abdbf97ab21b5f2f633824707801826501bcc6aa12be8",
)


class FixedCenterCommutatorCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    amplitude: PositiveRational
    support_count: PositiveInteger
    mixed_support_count: PositiveInteger
    relative_planar_distance_squared: PositiveRational
    launch_digests: tuple[Digest, Digest, Digest, Digest]
    center_mixing_moment: PositiveRational
    false_curl_weighted_pairing: Rational
    false_curl_unweighted_pairing: Rational
    nonlinear_constant: PositiveRational
    bootstrap_threshold: PositiveRational

    @model_validator(mode="after")
    def reconstructs_every_claimed_value(self) -> Self:
        expected = _certificate_values()
        if self.amplitude != AMPLITUDE:
            raise ValueError("the fixed transverse amplitude changed")
        if (self.support_count, self.mixed_support_count) != (
            expected.support_count,
            expected.mixed_support_count,
        ):
            raise ValueError("the full three-dimensional support ledger changed")
        if self.relative_planar_distance_squared != expected.relative_planar_distance_squared:
            raise ValueError("the planar-distance ratio must be reconstructed")
        if self.launch_digests != expected.launch_digests:
            raise ValueError("the launch jets must be reconstructed")
        if self.center_mixing_moment != expected.center_mixing_moment:
            raise ValueError("the finite-center moment must be reconstructed")
        if (
            self.false_curl_weighted_pairing,
            self.false_curl_unweighted_pairing,
        ) != (
            expected.false_curl_weighted_pairing,
            expected.false_curl_unweighted_pairing,
        ):
            raise ValueError("the false curl-skew counterexample changed")
        if (
            self.nonlinear_constant,
            self.bootstrap_threshold,
        ) != (
            NONLINEAR_CONSTANT,
            BOOTSTRAP_THRESHOLD,
        ):
            raise ValueError("the self-error bootstrap boundary changed")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    mixed_support_count: PositiveInteger
    relative_planar_distance_squared: PositiveRational
    launch_digests: tuple[Digest, Digest, Digest, Digest]
    center_mixing_moment: PositiveRational
    false_curl_weighted_pairing: Rational
    false_curl_unweighted_pairing: Rational


def _digest(value: Rational) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


def _fixed_center() -> ExactField:
    return moving._add(
        moving._scale(b46._shape_base(), Fraction(b46.STRENGTH)),
        b46._scalar_field(Fraction(20)),
        moving._scale(b53._unit_shear(), AMPLITUDE),
    )


def _fixed_planar_base() -> ExactField:
    return moving._add(
        moving._scale(b46._shape_base(), Fraction(b46.STRENGTH)),
        b46._scalar_field(Fraction(20)),
    )


def _normalized_b(field: ExactField, dilation: PositiveInteger) -> ExactField:
    return {
        mode: exact._vector_scale(
            value,
            (
                1 + Fraction(exact._mode_squared(mode), dilation**2),
                Fraction(),
            ),
        )
        for mode, value in field.items()
    }


def _mode_cross(left: exact.Mode, right: exact.Mode) -> IntegerVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _mode_dot(left: IntegerVector, right: exact.Mode) -> int:
    return sum(
        (
            left_component * right_component
            for left_component, right_component in zip(left, right, strict=True)
        ),
        start=0,
    )


def _weighted_mode_energy(
    mode: exact.Mode,
    value: exact.ExactVector,
    dilation: PositiveInteger,
) -> Rational:
    weight = 1 + Fraction(exact._mode_squared(mode), dilation**2)
    return weight**2 * jet._l2_inner({mode: value}, {mode: value})


def _relative_planar_distance_squared(field: ExactField) -> Rational:
    energies = {
        mode: _weighted_mode_energy(mode, value, b46.DILATION) for mode, value in field.items()
    }
    total = sum(energies.values(), start=Fraction())
    normals = {
        normal
        for left, right in combinations(field, 2)
        if (normal := _mode_cross(left, right)) != (0, 0, 0)
    }
    missed = min(
        sum(
            (energy for mode, energy in energies.items() if _mode_dot(normal, mode) != 0),
            start=Fraction(),
        )
        for normal in normals
    )
    return missed / total


def _vector_box_norm(value: exact.ExactVector) -> Rational:
    return sum(
        (abs(component[0]) + abs(component[1]) for component in value),
        start=Fraction(),
    )


def _mixing_moment(field: ExactField) -> Rational:
    result = Fraction()
    for mode, value in field.items():
        radius_one = Fraction(sum(map(abs, mode)), b46.DILATION)
        heat = Fraction(exact._mode_squared(mode), b46.DILATION**2)
        normalized_value = _vector_box_norm(value) / b46.DILATION
        result += normalized_value * (heat / 2 + 2 * radius_one + 2 * radius_one * (1 + heat))
    return result


def _normalized_linearization(center: ExactField, error: ExactField) -> ExactField:
    curl_sum = moving._add(
        exact._cross_convolution(center, exact._field_curl(error)),
        exact._cross_convolution(error, exact._field_curl(center)),
    )
    return moving._scale(
        exact._project_field(curl_sum),
        Fraction(1, b46.DILATION),
    )


def _launch_jets(field: ExactField) -> tuple[Rational, Rational, Rational, Rational]:
    first = moving._scale(
        b42._actual_first(field),
        Fraction(1, b46.DILATION**2),
    )
    low = b37._sharp_low(field, b46.CUTOFF)
    energy = Fraction(1, 2) * jet._l2_inner(low, low)
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching_first = moving._stretching_derivative(field, first)
    flux_first = b42._low_flux_first(field, first, b46.CUTOFF)
    signal_first = 2 * stretching_first * energy - flux_first * enstrophy
    gamma_first = palinstrophy * signal_first - enstrophy**2 * stretching_first
    return stretching_first, flux_first, signal_first, gamma_first


def _false_curl_skew_pairings() -> tuple[Rational, Rational]:
    dilation = 2
    center: ExactField = {}
    error: ExactField = {}
    exact._set_hermitian_mode(
        center,
        (1, 0, 0),
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, (Fraction(-1), Fraction())),
    )
    exact._set_hermitian_mode(
        error,
        (0, 1, 0),
        (exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN, (Fraction(1), Fraction())),
    )
    exact._set_hermitian_mode(
        error,
        (1, 1, 0),
        (
            (Fraction(), Fraction(1)),
            (Fraction(), Fraction(-1)),
            exact.ZERO_GAUSSIAN,
        ),
    )
    curl_polarized = exact._project_field(
        exact._cross_convolution(center, exact._field_curl(error))
    )
    weighted = jet._l2_inner(
        _normalized_b(curl_polarized, dilation),
        _normalized_b(error, dilation),
    )
    return weighted, jet._l2_inner(curl_polarized, error)


def _certificate_values() -> _CertificateValues:
    field = _fixed_center()
    shear = b53._unit_shear()
    base = _fixed_planar_base()
    mixed = moving._add(
        exact._nonlinear(field),
        moving._scale(exact._nonlinear(base), Fraction(-1)),
        moving._scale(exact._nonlinear(shear), Fraction(-1)),
    )
    weighted_pairing, unweighted_pairing = _false_curl_skew_pairings()
    launch = _launch_jets(field)
    return _CertificateValues(
        support_count=len(field),
        mixed_support_count=len(mixed),
        relative_planar_distance_squared=_relative_planar_distance_squared(field),
        launch_digests=(
            _digest(launch[0]),
            _digest(launch[1]),
            _digest(launch[2]),
            _digest(launch[3]),
        ),
        center_mixing_moment=_mixing_moment(field),
        false_curl_weighted_pairing=weighted_pairing,
        false_curl_unweighted_pairing=unweighted_pairing,
    )


def _certificate() -> FixedCenterCommutatorCertificate:
    values = _certificate_values()
    return FixedCenterCommutatorCertificate(
        amplitude=AMPLITUDE,
        support_count=values.support_count,
        mixed_support_count=values.mixed_support_count,
        relative_planar_distance_squared=values.relative_planar_distance_squared,
        launch_digests=values.launch_digests,
        center_mixing_moment=values.center_mixing_moment,
        false_curl_weighted_pairing=values.false_curl_weighted_pairing,
        false_curl_unweighted_pairing=values.false_curl_unweighted_pairing,
        nonlinear_constant=NONLINEAR_CONSTANT,
        bootstrap_threshold=BOOTSTRAP_THRESHOLD,
    )


def test_fixed_amplitude_center_has_quantitative_geometry_and_launch() -> None:
    certificate = _certificate()
    assert certificate.support_count == EXPECTED_SUPPORT_COUNT
    assert certificate.mixed_support_count == EXPECTED_MIXED_SUPPORT_COUNT
    assert certificate.relative_planar_distance_squared > Fraction(1, 10**14)
    field = _fixed_center()
    assert moving._inner(field, exact._nonlinear(field)) == 0
    assert b42._low_flux(field, b46.CUTOFF) == 0
    assert all(value > 0 for value in _launch_jets(field))
    assert certificate.launch_digests == EXPECTED_LAUNCH_DIGESTS


def test_detached_geometry_and_launch_jet_forgery_are_rejected() -> None:
    certificate = _certificate()
    with pytest.raises(ValidationError, match="planar-distance ratio"):
        FixedCenterCommutatorCertificate.model_validate(
            {
                **certificate.model_dump(),
                "relative_planar_distance_squared": (
                    certificate.relative_planar_distance_squared + Fraction(1, 10**30)
                ),
            }
        )
    with pytest.raises(ValidationError, match="launch jets"):
        FixedCenterCommutatorCertificate.model_validate(
            {
                **certificate.model_dump(),
                "launch_digests": (
                    *certificate.launch_digests[:3],
                    "0" * 64,
                ),
            }
        )


def test_curl_polarization_has_an_exact_false_skew_counterexample() -> None:
    certificate = _certificate()
    assert certificate.false_curl_weighted_pairing == Fraction(9, 2)
    assert certificate.false_curl_unweighted_pairing == Fraction(2)


def test_shift_weights_and_self_error_bootstrap_are_exact() -> None:
    certificate = _certificate()
    assert certificate.center_mixing_moment > 0
    assert certificate.bootstrap_threshold == Fraction(1, 5_825_830)
    modes: tuple[exact.Mode, ...] = tuple(
        (first, second, third)
        for first in range(-4, 5)
        for second in range(-4, 5)
        for third in range(-4, 5)
    )
    for center_mode in modes:
        center_heat = Fraction(exact._mode_squared(center_mode), 13**2)
        for error_mode in modes:
            error_heat = Fraction(exact._mode_squared(error_mode), 13**2)
            output = exact._add_modes(center_mode, error_mode)
            output_weight = 1 + Fraction(exact._mode_squared(output), 13**2)
            assert output_weight <= 2 * (1 + center_heat) * (1 + error_heat)
            assert 4 * error_heat <= (1 + error_heat) ** 2


def test_finite_center_commutator_bound_replays_on_a_nonzero_error() -> None:
    center = moving._scale(_fixed_center(), Fraction(1, b46.DILATION))
    error = moving._scale(
        b42._actual_first(_fixed_center()),
        Fraction(1, b46.DILATION**3),
    )
    weighted_error = _normalized_b(error, b46.DILATION)
    weighted_linearization = _normalized_b(
        _normalized_linearization(center, error),
        b46.DILATION,
    )
    pairing = jet._l2_inner(weighted_error, weighted_linearization)
    upper = _mixing_moment(_fixed_center()) * jet._l2_inner(
        weighted_error,
        weighted_error,
    )
    assert pairing != 0
    assert abs(pairing) <= upper


def test_proof_freezes_the_valid_lemma_and_every_open_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "fixed amplitude `A=1`",
        "relative distance greater than `10^-7`",
        "40 mixed modes",
        "curl-polarized shortcut is false",
        "advective polarization",
        "transport commutator",
        "stretching term does not cancel",
        "C_mix[p]",
        "projected residual `-P_N r_6`",
        "1/5825830",
        "sixth-order residual inequality remains open",
        "not a `Gamma=1` theorem",
        "global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
