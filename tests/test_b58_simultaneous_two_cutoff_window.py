from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Self

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
import test_b46_sixth_order_h2_tail_residence as interval
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type ScopeStatement = Annotated[str, Field(min_length=1)]

SOURCE_DIAGNOSTICS_DIGEST = "22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555"
EXTENDED_RIGHT = Fraction(1, 100_000_000)
COMMON_WINDOW = (Fraction(1, 500_000_000), EXTENDED_RIGHT)
PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "b58-simultaneous-two-cutoff-window.md"
)
NONCLAIMS = (
    "no Gamma crossing theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class DynamicTailLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    mixing_cap: PositiveRational
    forcing: PositiveRational
    denominator: PositiveRational
    normalized_tail: PositiveRational
    physical_tail: PositiveRational

    @model_validator(mode="after")
    def reconstructs_extended_tail(self) -> Self:
        if self != _dynamic_tail(self.horizon):
            raise ValueError("the extended quartic tail must be reconstructed")
        return self


class ExtendedChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: diagnostics.ChartName
    domain: Interval
    slab: diagnostics.DiagnosticSlab

    @model_validator(mode="after")
    def retains_chart_identity(self) -> Self:
        source = _source_chart(self.source_name)
        if self.domain != (source.window[0], EXTENDED_RIGHT):
            raise ValueError("the extended chart domain changed")
        if self.slab.name != "bridge" or self.slab.domain != self.domain:
            raise ValueError("the extended chart must be one complete bridge")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    tail: DynamicTailLedger
    charts: tuple[ExtendedChart, ExtendedChart]


class SimultaneousTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_diagnostics_digest: Digest
    tail: DynamicTailLedger
    charts: tuple[ExtendedChart, ExtendedChart]
    common_window: Interval
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_simultaneous_orientation(self) -> Self:
        expected = _certificate_values()
        if self.source_diagnostics_digest != SOURCE_DIAGNOSTICS_DIGEST:
            raise ValueError("the source diagnostic certificate changed")
        if (self.tail, self.charts, self.common_window) != (
            expected.tail,
            expected.charts,
            COMMON_WINDOW,
        ):
            raise ValueError("the simultaneous two-cutoff ledger changed")
        for chart in self.charts:
            slab = chart.slab
            signs = (
                slab.primitives[1][0] > 0,
                slab.primitives[2][0] > 0,
                slab.primitives[3][0] > 0,
                slab.signal[0] > 0,
                slab.gamma[0] > 0,
                slab.p2[0] > 0,
            )
            if not all(signs):
                raise ValueError("the extended positive orientation failed")
            if not (
                chart.domain[0] <= self.common_window[0] < self.common_window[1] <= chart.domain[1]
            ):
                raise ValueError("the common window must lie in both cutoff charts")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the simultaneous-window theorem boundary changed")
        return self


@cache
def _source_certificate() -> diagnostics.TwoScaleDiagnosticsCertificate:
    certificate_bytes = diagnostics.CERTIFICATE_PATH.read_bytes()
    if hashlib.sha256(certificate_bytes).hexdigest() != SOURCE_DIAGNOSTICS_DIGEST:
        raise ValueError("the source diagnostic bytes changed")
    return diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(certificate_bytes)


def _source_chart(name: diagnostics.ChartName) -> diagnostics.DiagnosticChart:
    charts = _source_certificate().charts
    return charts[0] if name == "high" else charts[1]


@cache
def _dynamic_tail(horizon: PositiveRational) -> DynamicTailLedger:
    source_tail = diagnostics._tail_certificate()
    mixing_cap = 2 * sum(
        (moment * horizon**degree for degree, moment in enumerate(source_tail.wiener[3])),
        start=Fraction(),
    )
    forcing = sum(
        (
            moment * horizon ** (degree + 1) / (degree + 1)
            for degree, moment in enumerate(source_tail.residual_moments, start=4)
        ),
        start=Fraction(),
    )
    denominator = 1 - (mixing_cap + Fraction(1, 4)) * horizon
    if denominator <= 0:
        raise ValueError("the extended finite-center denominator did not close")
    normalized_tail = forcing / denominator
    if normalized_tail >= source_tail.bootstrap_threshold:
        raise ValueError("the extended nonlinear bootstrap did not close")
    return DynamicTailLedger.model_construct(
        horizon=horizon,
        mixing_cap=mixing_cap,
        forcing=forcing,
        denominator=denominator,
        normalized_tail=normalized_tail,
        physical_tail=source_tail.common_dilation * normalized_tail,
    )


def _transfer_errors(time: PositiveRational) -> diagnostics.ErrorQuintet:
    source_tail = diagnostics._tail_certificate()
    tail = _dynamic_tail(time)
    dilation = source_tail.common_dilation
    physical_center = dilation * sum(
        (moment * time**degree for degree, moment in enumerate(source_tail.wiener[2])),
        start=Fraction(),
    )
    quadratic = 2 * physical_center * tail.physical_tail + tail.physical_tail**2
    cubic = (
        3 * physical_center**2 * tail.physical_tail
        + 3 * physical_center * tail.physical_tail**2
        + tail.physical_tail**3
    )
    return (
        quadratic / 2,
        dilation**2 * quadratic,
        dilation**4 * quadratic,
        dilation**3 * source_tail.lattice_constant * cubic,
        dilation * source_tail.lattice_constant * cubic,
    )


def _extended_slab(source: diagnostics.DiagnosticChart) -> diagnostics.DiagnosticSlab:
    domain = (source.window[0], EXTENDED_RIGHT)
    source_tail = diagnostics._tail_certificate()
    physical_series = diagnostics._physical_primitive_series(source.normalized_primitives)
    high = diagnostics._high_remainders(source_tail.wiener, EXTENDED_RIGHT)
    transfer = _transfer_errors(EXTENDED_RIGHT)
    primitive_values = tuple(
        interval._add_intervals(
            interval._add_intervals(
                interval._polynomial_interval(series, domain),
                (-high_error, high_error),
            ),
            (-transfer_error, transfer_error),
        )
        for series, high_error, transfer_error in zip(
            physical_series,
            high,
            transfer,
            strict=True,
        )
    )
    primitives = (
        primitive_values[0],
        primitive_values[1],
        primitive_values[2],
        primitive_values[3],
        primitive_values[4],
    )
    signal, gamma = diagnostics._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=high,
        transfer_errors=transfer,
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=diagnostics._p2_interval(primitives, source.cutoff),
    )


def _extended_chart(name: diagnostics.ChartName) -> ExtendedChart:
    source = _source_chart(name)
    return ExtendedChart(
        source_name=name,
        domain=(source.window[0], EXTENDED_RIGHT),
        slab=_extended_slab(source),
    )


@cache
def _certificate_values() -> _CertificateValues:
    return _CertificateValues(
        tail=_dynamic_tail(EXTENDED_RIGHT),
        charts=(_extended_chart("high"), _extended_chart("low")),
    )


@cache
def _certificate() -> SimultaneousTwoCutoffCertificate:
    values = _certificate_values()
    return SimultaneousTwoCutoffCertificate(
        source_diagnostics_digest=SOURCE_DIAGNOSTICS_DIGEST,
        tail=values.tail,
        charts=values.charts,
        common_window=COMMON_WINDOW,
        nonclaims=NONCLAIMS,
    )


def test_extended_quartic_tail_closes_at_one_eighth_power() -> None:
    certificate = _certificate()

    assert certificate.tail.horizon == EXTENDED_RIGHT
    assert certificate.tail.denominator > Fraction(999, 1_000)
    assert certificate.tail.normalized_tail < Fraction(1, 10**21)
    assert certificate.tail.normalized_tail < diagnostics._tail_certificate().bootstrap_threshold


def test_both_cutoffs_retain_positive_orientation_on_a_common_window() -> None:
    certificate = _certificate()

    assert certificate.common_window == COMMON_WINDOW
    for chart in certificate.charts:
        assert chart.slab.primitives[1][0] > 0
        assert chart.slab.primitives[2][0] > 0
        assert chart.slab.primitives[3][0] > 0
        assert chart.slab.signal[0] > 0
        assert chart.slab.gamma[0] > 0
        assert chart.slab.p2[0] > 0


def test_simultaneous_window_forgery_is_rejected() -> None:
    certificate = _certificate()
    forgery = certificate.model_dump()
    forged_chart = certificate.charts[0].model_dump()
    forged_slab = certificate.charts[0].slab.model_dump()
    forged_slab["gamma"] = (
        certificate.charts[0].slab.gamma[0] + Fraction(1),
        certificate.charts[0].slab.gamma[1] + Fraction(1),
    )
    forged_chart["slab"] = forged_slab
    forgery["charts"] = (forged_chart, certificate.charts[1].model_dump())

    with pytest.raises(ValidationError, match="slab products"):
        SimultaneousTwoCutoffCertificate.model_validate(forgery)


def test_proof_records_the_simultaneous_result_and_global_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "same exact solution",
        "simultaneously",
        "common normalized window",
        "`Gamma>1` at both cutoffs",
        "no `Gamma=1` crossing",
        "no open-ball theorem",
        "no global regularity",
        "Clay problem",
    )

    assert all(phrase in proof for phrase in required_phrases)
