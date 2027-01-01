from __future__ import annotations

from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import b46_fixed_center_p6_generator as generator
import pytest
import test_b46_fixed_center_h2_commutator as commutator
import test_b55_periodic_dilation_recurrence_obstruction as dilation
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
type ChartName = Literal["low", "high"]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b56-attenuated-two-scale-launch.md"
SCHEMA_VERSION = "b56-attenuated-two-scale-launch-v1"
SCALE = 2
COMMON_DILATION = SCALE * b46.DILATION
LOW_CUTOFF = b46.CUTOFF
HIGH_CUTOFF = SCALE * b46.CUTOFF
AMPLITUDE = Fraction(1, 9)
FAILED_SIMPLE_AMPLITUDE = Fraction(1, 8)
NATURAL_AMPLITUDE = Fraction(1)
EXPECTED_SUPPORT_COUNT = 44
EXPECTED_CROSS_COUNT = 358
EXPECTED_THRESHOLD = Fraction(
    7_950_238_719_677_511_202_612_040_348_520_772_124_596_895_878_366_596_959_447,
    509_003_010_771_469_694_626_870_827_290_486_708_229_579_499_497_419_958_994_240,
)
NONCLAIMS = (
    "no certified passage window",
    "no two-scale recurrence theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no global regularity theorem",
    "no Clay solution",
)


class LaunchChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: ChartName
    cutoff: PositiveInteger
    energy: PositiveRational
    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    stretching: Rational
    flux: Rational
    stretching_prime: PositiveRational
    flux_prime: Rational
    signal_prime: PositiveRational
    gamma_prime: PositiveRational
    p2_margin: PositiveRational

    @model_validator(mode="after")
    def reconstructs_products_and_chart(self) -> Self:
        expected_cutoff = LOW_CUTOFF if self.name == "low" else HIGH_CUTOFF
        if self.cutoff != expected_cutoff:
            raise ValueError("the chart cutoff must be reconstructed from its name")
        if self.stretching != 0 or self.flux != 0:
            raise ValueError("the balanced composite must retain both launch zeros")
        expected_signal_prime = (
            2 * self.stretching_prime * self.energy - self.flux_prime * self.enstrophy
        )
        expected_gamma_prime = (
            self.palinstrophy * expected_signal_prime - self.enstrophy**2 * self.stretching_prime
        )
        if (
            self.signal_prime,
            self.gamma_prime,
            self.p2_margin,
        ) != (
            expected_signal_prime,
            expected_gamma_prime,
            self.cutoff**2 * self.enstrophy - self.palinstrophy,
        ):
            raise ValueError("the launch chart products must be reconstructed")
        return self


class _LaunchValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    cross_count: PositiveInteger
    composite_digest: Digest
    first_digest: Digest
    natural_high_ball_miss_squared: PositiveRational
    dilated_b55_initial_radius: PositiveRational
    p2_threshold: PositiveRational
    natural_low_p2: Rational
    failed_simple_low_p2: Rational
    promoted_low_p2: PositiveRational
    promoted_high_p2: PositiveRational
    charts: tuple[LaunchChart, LaunchChart]


class TwoScaleLaunchCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Annotated[str, Field(pattern=r"^b56-attenuated-two-scale-launch-v1$")]
    scale: PositiveInteger
    common_dilation: PositiveInteger
    low_cutoff: PositiveInteger
    high_cutoff: PositiveInteger
    amplitude: PositiveRational
    failed_simple_amplitude: PositiveRational
    natural_amplitude: PositiveRational
    support_count: PositiveInteger
    cross_count: PositiveInteger
    composite_digest: Digest
    first_digest: Digest
    natural_high_ball_miss_squared: PositiveRational
    dilated_b55_initial_radius: PositiveRational
    p2_threshold: PositiveRational
    natural_low_p2: Rational
    failed_simple_low_p2: Rational
    promoted_low_p2: PositiveRational
    promoted_high_p2: PositiveRational
    charts: tuple[LaunchChart, LaunchChart]
    nonclaims: tuple[str, ...]

    @model_validator(mode="after")
    def reconstructs_the_literal_launch(self) -> Self:
        if (
            self.schema_version,
            self.scale,
            self.common_dilation,
            self.low_cutoff,
            self.high_cutoff,
            self.amplitude,
            self.failed_simple_amplitude,
            self.natural_amplitude,
        ) != (
            SCHEMA_VERSION,
            SCALE,
            COMMON_DILATION,
            LOW_CUTOFF,
            HIGH_CUTOFF,
            AMPLITUDE,
            FAILED_SIMPLE_AMPLITUDE,
            NATURAL_AMPLITUDE,
        ):
            raise ValueError("the predeclared two-scale launch changed")
        expected = _launch_values()
        if (
            self.support_count,
            self.cross_count,
            self.composite_digest,
            self.first_digest,
            self.natural_high_ball_miss_squared,
            self.dilated_b55_initial_radius,
            self.p2_threshold,
            self.natural_low_p2,
            self.failed_simple_low_p2,
            self.promoted_low_p2,
            self.promoted_high_p2,
            self.charts,
        ) != (
            expected.support_count,
            expected.cross_count,
            expected.composite_digest,
            expected.first_digest,
            expected.natural_high_ball_miss_squared,
            expected.dilated_b55_initial_radius,
            expected.p2_threshold,
            expected.natural_low_p2,
            expected.failed_simple_low_p2,
            expected.promoted_low_p2,
            expected.promoted_high_p2,
            expected.charts,
        ):
            raise ValueError("every launch scalar must be reconstructed from the literal field")
        if not (
            self.natural_high_ball_miss_squared > 1
            and self.dilated_b55_initial_radius < Fraction(1, 2**105)
            and self.natural_low_p2 < 0
            and self.failed_simple_low_p2 < 0
            and self.promoted_low_p2 > 0
            and self.promoted_high_p2 > 0
        ):
            raise ValueError("the natural obstruction or promoted chart signs failed")
        if self.p2_threshold != EXPECTED_THRESHOLD:
            raise ValueError("the exact simultaneous P2 threshold changed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the launch theorem boundary changed")
        return self


@cache
def _fixed_center() -> ExactField:
    return commutator._fixed_center()


@cache
def _high_center() -> ExactField:
    return dilation._dilate_field(_fixed_center(), SCALE, 1)


@cache
def _composite(amplitude: Rational) -> ExactField:
    return moving._add(
        _fixed_center(),
        moving._scale(_high_center(), amplitude),
    )


def _p2_margin(field: ExactField, cutoff: PositiveInteger) -> Rational:
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    return cutoff**2 * enstrophy - palinstrophy


def _launch_chart(field: ExactField, name: ChartName) -> LaunchChart:
    cutoff = LOW_CUTOFF if name == "low" else HIGH_CUTOFF
    first = b42._actual_first(field)
    nonlinear = exact._nonlinear(field)
    low = b37._sharp_low(field, cutoff)
    energy = jet._l2_inner(low, low) / 2
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching = moving._inner(field, nonlinear)
    flux = jet._l2_inner(low, nonlinear)
    stretching_prime = moving._stretching_derivative(field, first)
    flux_prime = b42._low_flux_first(field, first, cutoff)
    signal_prime = 2 * stretching_prime * energy - flux_prime * enstrophy
    gamma_prime = palinstrophy * signal_prime - enstrophy**2 * stretching_prime
    return LaunchChart(
        name=name,
        cutoff=cutoff,
        energy=energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        stretching=stretching,
        flux=flux,
        stretching_prime=stretching_prime,
        flux_prime=flux_prime,
        signal_prime=signal_prime,
        gamma_prime=gamma_prime,
        p2_margin=cutoff**2 * enstrophy - palinstrophy,
    )


@cache
def _p2_threshold() -> Rational:
    base_margin = _p2_margin(_fixed_center(), LOW_CUTOFF)
    natural_margin = _p2_margin(_composite(NATURAL_AMPLITUDE), LOW_CUTOFF)
    high_coefficient = natural_margin - base_margin
    if not (base_margin > 0 > high_coefficient):
        raise ValueError("the low-cutoff P2 margin does not define a positive threshold")
    return -base_margin / high_coefficient


@cache
def _b55_certificate() -> generator.FixedCenterPassageCertificate:
    return generator.FixedCenterPassageCertificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_text()
    )


@cache
def _launch_values() -> _LaunchValues:
    base = _fixed_center()
    high = _high_center()
    natural = _composite(NATURAL_AMPLITUDE)
    promoted = _composite(AMPLITUDE)
    first = b42._actual_first(promoted)
    mixed = moving._add(
        exact._nonlinear(natural),
        moving._scale(exact._nonlinear(base), Fraction(-1)),
        moving._scale(exact._nonlinear(high), Fraction(-1)),
    )
    b55_certificate = _b55_certificate()
    return _LaunchValues(
        support_count=len(promoted),
        cross_count=len(mixed),
        composite_digest=generator._field_digest(promoted),
        first_digest=generator._field_digest(first),
        natural_high_ball_miss_squared=dilation._adaptive_norm_squared(base, COMMON_DILATION),
        dilated_b55_initial_radius=SCALE * b55_certificate.initial_radius,
        p2_threshold=_p2_threshold(),
        natural_low_p2=_p2_margin(natural, LOW_CUTOFF),
        failed_simple_low_p2=_p2_margin(_composite(FAILED_SIMPLE_AMPLITUDE), LOW_CUTOFF),
        promoted_low_p2=_p2_margin(promoted, LOW_CUTOFF),
        promoted_high_p2=_p2_margin(promoted, HIGH_CUTOFF),
        charts=(
            _launch_chart(promoted, "low"),
            _launch_chart(promoted, "high"),
        ),
    )


@cache
def _certificate() -> TwoScaleLaunchCertificate:
    values = _launch_values()
    return TwoScaleLaunchCertificate(
        schema_version=SCHEMA_VERSION,
        scale=SCALE,
        common_dilation=COMMON_DILATION,
        low_cutoff=LOW_CUTOFF,
        high_cutoff=HIGH_CUTOFF,
        amplitude=AMPLITUDE,
        failed_simple_amplitude=FAILED_SIMPLE_AMPLITUDE,
        natural_amplitude=NATURAL_AMPLITUDE,
        support_count=values.support_count,
        cross_count=values.cross_count,
        composite_digest=values.composite_digest,
        first_digest=values.first_digest,
        natural_high_ball_miss_squared=values.natural_high_ball_miss_squared,
        dilated_b55_initial_radius=values.dilated_b55_initial_radius,
        p2_threshold=values.p2_threshold,
        natural_low_p2=values.natural_low_p2,
        failed_simple_low_p2=values.failed_simple_low_p2,
        promoted_low_p2=values.promoted_low_p2,
        promoted_high_p2=values.promoted_high_p2,
        charts=values.charts,
        nonclaims=NONCLAIMS,
    )


def test_natural_dilate_is_outside_the_high_ball_and_fails_low_p2() -> None:
    certificate = _certificate()
    assert certificate.support_count == EXPECTED_SUPPORT_COUNT
    assert certificate.cross_count == EXPECTED_CROSS_COUNT
    assert certificate.natural_high_ball_miss_squared > 1
    assert certificate.dilated_b55_initial_radius < Fraction(1, 2**105)
    assert certificate.natural_low_p2 < 0


def test_exact_threshold_selects_one_ninth_and_rejects_one_eighth() -> None:
    certificate = _certificate()
    assert certificate.p2_threshold == EXPECTED_THRESHOLD
    assert FAILED_SIMPLE_AMPLITUDE**2 > certificate.p2_threshold
    assert AMPLITUDE**2 < certificate.p2_threshold
    assert certificate.failed_simple_low_p2 < 0 < certificate.promoted_low_p2
    assert certificate.promoted_high_p2 > 0


def test_both_promoted_launch_charts_have_positive_first_orientation() -> None:
    certificate = _certificate()
    assert tuple(chart.name for chart in certificate.charts) == ("low", "high")
    for chart in certificate.charts:
        assert chart.stretching == chart.flux == 0
        assert chart.stretching_prime > 0
        assert chart.signal_prime > 0
        assert chart.gamma_prime > 0
        assert chart.p2_margin > 0


def test_synchronized_launch_forgery_is_rejected() -> None:
    certificate = _certificate()
    forgery = certificate.model_dump()
    forgery["p2_threshold"] = certificate.p2_threshold + Fraction(1, 10**40)
    forgery["promoted_low_p2"] = certificate.promoted_low_p2 + Fraction(1)
    with pytest.raises(ValidationError, match="every launch scalar"):
        TwoScaleLaunchCertificate.model_validate(forgery)


def test_proof_records_the_launch_theorem_and_exact_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "fixed amplitude `a=1/9`",
        "358 mixed modes",
        "natural amplitude `a=1`",
        "`a=1/8` fails",
        "both launch charts",
        "`Gamma` is undefined at launch",
        "No launch-time value of `Gamma`",
        "no certified passage window",
        "no two-scale recurrence theorem",
        "no global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
