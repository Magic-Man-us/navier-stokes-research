from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type ScalarSeries = tuple[Rational, ...]
type PrimitiveSeries = tuple[ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries]
type PrimitiveIntervals = tuple[Interval, Interval, Interval, Interval, Interval]
type ErrorQuintet = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type DominantComponent = Literal["linear actual-state stretching transfer"]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIAGNOSTICS_PATH = REPOSITORY_ROOT / "proofs" / "b57-two-scale-p4-diagnostics.json"
SOURCE_B58_PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b58-simultaneous-two-cutoff-window.md"
SOURCE_B58_TEST_PATH = REPOSITORY_ROOT / "tests" / "test_b58_simultaneous_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b59-adaptive-two-cutoff-window.md"
SOURCE_DIAGNOSTICS_DIGEST = "22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555"
SOURCE_B58_PROOF_DIGEST = "df244ca09434fb682fb9524f1f29d0d6c378a7116a0d10d8bc565084472ced13"
SOURCE_B58_TEST_DIGEST = "a6e255b7876b487d2cc3109fe21915ff1942440f7244559bae4f41f12eb11e6a"
NANOSECOND = Fraction(1, 1_000_000_000)
COMMON_SLABS: tuple[Interval, ...] = (
    (2 * NANOSECOND, 10 * NANOSECOND),
    (10 * NANOSECOND, 20 * NANOSECOND),
    (20 * NANOSECOND, 30 * NANOSECOND),
    (30 * NANOSECOND, 40 * NANOSECOND),
    (40 * NANOSECOND, 50 * NANOSECOND),
    (50 * NANOSECOND, 52 * NANOSECOND),
    (52 * NANOSECOND, 54 * NANOSECOND),
    (54 * NANOSECOND, 55 * NANOSECOND),
)
COMMON_WINDOW = (2 * NANOSECOND, 55 * NANOSECOND)
REJECTED_EXTENSION = (55 * NANOSECOND, 56 * NANOSECOND)
NONCLAIMS = (
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no statement beyond the certified slab union",
    "the rejected extension is certificate insufficiency, not an opposite-sign theorem",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    diagnostics_digest: Digest
    b58_proof_digest: Digest
    b58_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self != _source_locks():
            raise ValueError("the sealed B57/B58 source bytes changed")
        return self


class DynamicTailLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    mixing_cap: PositiveRational
    forcing: PositiveRational
    denominator: PositiveRational
    normalized_tail: PositiveRational
    physical_tail: PositiveRational

    @model_validator(mode="after")
    def reconstructs_dynamic_tail(self) -> Self:
        if self != _dynamic_tail(self.horizon):
            raise ValueError("the dynamic quartic tail must be reconstructed")
        return self


class TransferDecomposition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    time: PositiveRational
    physical_center: PositiveRational
    physical_tail: PositiveRational
    linear_transfer: PositiveRational
    quadratic_transfer: PositiveRational
    cubic_transfer: PositiveRational
    total_stretching_transfer: PositiveRational

    @model_validator(mode="after")
    def reconstructs_stretching_transfer(self) -> Self:
        if self != _transfer_decomposition(self.time):
            raise ValueError("the actual-state stretching transfer must be reconstructed")
        return self


class AdaptiveSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: diagnostics.ChartName
    domain: Interval
    tail: DynamicTailLedger
    enclosure: diagnostics.DiagnosticSlab

    @model_validator(mode="after")
    def reconstructs_local_enclosure(self) -> Self:
        if not (Fraction() < self.domain[0] < self.domain[1]):
            raise ValueError("the adaptive slab domain must be positive and ordered")
        if self.tail.horizon != self.domain[1]:
            raise ValueError("each slab must use its own right-endpoint tail")
        if self != _adaptive_slab(self.source_name, self.domain):
            raise ValueError("the adaptive slab must be independently reconstructed")
        return self


type SlabSequence = tuple[AdaptiveSlab, ...]


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: diagnostics.ChartName
    cutoff: PositiveInteger
    slabs: SlabSequence

    @model_validator(mode="after")
    def reconstructs_positive_chart(self) -> Self:
        source = _source_chart(self.source_name)
        if self.cutoff != source.cutoff:
            raise ValueError("the adaptive chart cutoff changed")
        if tuple(slab.domain for slab in self.slabs) != COMMON_SLABS:
            raise ValueError("the exact common slab partition changed")
        expected = tuple(_adaptive_slab(self.source_name, domain) for domain in COMMON_SLABS)
        if self.slabs != expected:
            raise ValueError("every adaptive chart slab must be reconstructed")
        if not all(_slab_is_positive(slab.enclosure) for slab in self.slabs):
            raise ValueError("an adaptive slab lost its positive orientation")
        return self


class DominantErrorLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    domain: Interval
    center_stretching: Interval
    high_remainder: PositiveRational
    transfer: TransferDecomposition
    certified_lower: Rational
    dominant_component: DominantComponent

    @model_validator(mode="after")
    def reconstructs_rejected_extension(self) -> Self:
        if self != _dominant_error(self.domain):
            raise ValueError("the rejected-extension error decomposition must be reconstructed")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    tail: DynamicTailLedger
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_high_slab: diagnostics.DiagnosticSlab
    dominant_error: DominantErrorLedger


class AdaptiveTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    common_slabs: tuple[Interval, ...]
    common_window: Interval
    tail: DynamicTailLedger
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_high_slab: diagnostics.DiagnosticSlab
    dominant_error: DominantErrorLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_theorem_boundary(self) -> Self:
        expected = _certificate_values()
        if self.source_locks != _source_locks():
            raise ValueError("the theorem source locks changed")
        if (self.common_slabs, self.common_window) != (COMMON_SLABS, COMMON_WINDOW):
            raise ValueError("the exact adaptive common window changed")
        if (self.tail, self.charts, self.rejected_high_slab, self.dominant_error) != (
            expected.tail,
            expected.charts,
            expected.rejected_high_slab,
            expected.dominant_error,
        ):
            raise ValueError("the adaptive two-cutoff certificate changed")
        if tuple(chart.source_name for chart in self.charts) != ("high", "low"):
            raise ValueError("the high and low charts changed order")
        if any(left[1] != right[0] for left, right in pairwise(COMMON_SLABS)):
            raise ValueError("the common slab partition must be contiguous")
        if (COMMON_SLABS[0][0], COMMON_SLABS[-1][1]) != COMMON_WINDOW:
            raise ValueError("the slab union must equal the common window")
        if self.rejected_high_slab.primitives[3][0] >= 0:
            raise ValueError("the current high-cutoff T enclosure must reject the next slab")
        if not all(
            (
                self.rejected_high_slab.primitives[1][0] > 0,
                self.rejected_high_slab.primitives[2][0] > 0,
                self.rejected_high_slab.signal[0] > 0,
                self.rejected_high_slab.gamma[0] > 0,
                self.rejected_high_slab.p2[0] > 0,
            )
        ):
            raise ValueError("only the current high-cutoff T enclosure may reject the next slab")
        rejected = self.rejected_high_slab
        if not all(
            (
                rejected.primitives[1][0] > 0,
                rejected.primitives[2][0] > 0,
                rejected.signal[0] > 0,
                rejected.gamma[0] > 0,
                rejected.p2[0] > 0,
            )
        ):
            raise ValueError("only the current high-cutoff T enclosure may reject the next slab")
        transfer = self.dominant_error.transfer
        if not (
            transfer.linear_transfer > self.dominant_error.high_remainder
            and transfer.linear_transfer > transfer.quadratic_transfer + transfer.cubic_transfer
        ):
            raise ValueError("the stated dominant error component changed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the adaptive-window theorem boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_locks() -> SourceLocks:
    values = (
        _sha256(SOURCE_DIAGNOSTICS_PATH),
        _sha256(SOURCE_B58_PROOF_PATH),
        _sha256(SOURCE_B58_TEST_PATH),
    )
    expected = (
        SOURCE_DIAGNOSTICS_DIGEST,
        SOURCE_B58_PROOF_DIGEST,
        SOURCE_B58_TEST_DIGEST,
    )
    if values != expected:
        raise ValueError("the sealed B57/B58 source bytes changed")
    diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(
        SOURCE_DIAGNOSTICS_PATH.read_bytes()
    )
    return SourceLocks.model_construct(
        diagnostics_digest=values[0],
        b58_proof_digest=values[1],
        b58_test_digest=values[2],
    )


@cache
def _source_certificate() -> diagnostics.TwoScaleDiagnosticsCertificate:
    _source_locks()
    return diagnostics.TwoScaleDiagnosticsCertificate.model_validate_json(
        SOURCE_DIAGNOSTICS_PATH.read_bytes()
    )


def _source_chart(name: diagnostics.ChartName) -> diagnostics.DiagnosticChart:
    charts = _source_certificate().charts
    return charts[0] if name == "high" else charts[1]


def _add_intervals(left: Interval, right: Interval) -> Interval:
    return left[0] + right[0], left[1] + right[1]


def _negate_interval(value: Interval) -> Interval:
    return -value[1], -value[0]


def _subtract_intervals(left: Interval, right: Interval) -> Interval:
    return _add_intervals(left, _negate_interval(right))


def _multiply_intervals(left: Interval, right: Interval) -> Interval:
    products = tuple(left_value * right_value for left_value in left for right_value in right)
    return min(products), max(products)


def _scale_interval(value: Interval, scale: Rational) -> Interval:
    return _multiply_intervals(value, (scale, scale))


def _square_interval(value: Interval) -> Interval:
    if value[0] <= 0 <= value[1]:
        return Fraction(), max(value[0] ** 2, value[1] ** 2)
    squares = value[0] ** 2, value[1] ** 2
    return min(squares), max(squares)


def _polynomial_interval(coefficients: ScalarSeries, domain: Interval) -> Interval:
    result: Interval = (Fraction(), Fraction())
    for coefficient in reversed(coefficients):
        result = _add_intervals(
            _multiply_intervals(result, domain),
            (coefficient, coefficient),
        )
    return result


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
        raise ValueError("the dynamic finite-center denominator did not close")
    normalized_tail = forcing / denominator
    if normalized_tail >= source_tail.bootstrap_threshold:
        raise ValueError("the dynamic nonlinear bootstrap did not close")
    return DynamicTailLedger.model_construct(
        horizon=horizon,
        mixing_cap=mixing_cap,
        forcing=forcing,
        denominator=denominator,
        normalized_tail=normalized_tail,
        physical_tail=source_tail.common_dilation * normalized_tail,
    )


def _physical_primitive_series(primitives: PrimitiveSeries) -> PrimitiveSeries:
    energy, enstrophy, palinstrophy, stretching, flux = primitives
    dilation = diagnostics._tail_certificate().common_dilation
    return (
        tuple(dilation**2 * value for value in energy),
        tuple(dilation**2 * value for value in enstrophy),
        tuple(dilation**2 * value for value in palinstrophy),
        tuple(dilation**4 * value for value in stretching),
        tuple(dilation**4 * value for value in flux),
    )


def _high_remainders(time: PositiveRational) -> ErrorQuintet:
    source_tail = diagnostics._tail_certificate()
    wiener = source_tail.wiener
    quadratic_zero = sum(
        (
            wiener[0][left] * wiener[0][right] * time ** (left + right)
            for left in range(5)
            for right in range(5)
            if left + right >= 5
        ),
        start=Fraction(),
    )
    quadratic_two_zero = sum(
        (
            wiener[2][left] * wiener[0][right] * time ** (left + right)
            for left in range(5)
            for right in range(5)
            if left + right >= 5
        ),
        start=Fraction(),
    )
    quadratic_two = sum(
        (
            wiener[2][left] * wiener[2][right] * time ** (left + right)
            for left in range(5)
            for right in range(5)
            if left + right >= 5
        ),
        start=Fraction(),
    )
    cubic = 3 * sum(
        (
            wiener[2][first]
            * wiener[2][second]
            * wiener[3][third]
            * time ** (first + second + third)
            for first in range(5)
            for second in range(5)
            for third in range(5)
            if first + second + third >= 5
        ),
        start=Fraction(),
    )
    dilation = source_tail.common_dilation
    return (
        dilation**2 * quadratic_zero / 2,
        dilation**4 * quadratic_two_zero,
        dilation**6 * quadratic_two,
        dilation**6 * cubic,
        dilation**4 * cubic,
    )


@cache
def _transfer_decomposition(time: PositiveRational) -> TransferDecomposition:
    source_tail = diagnostics._tail_certificate()
    dilation = source_tail.common_dilation
    tail = _dynamic_tail(time)
    physical_center = dilation * sum(
        (moment * time**degree for degree, moment in enumerate(source_tail.wiener[2])),
        start=Fraction(),
    )
    linear_transfer = (
        dilation**3 * source_tail.lattice_constant * 3 * physical_center**2 * tail.physical_tail
    )
    quadratic_transfer = (
        dilation**3 * source_tail.lattice_constant * 3 * physical_center * tail.physical_tail**2
    )
    cubic_transfer = dilation**3 * source_tail.lattice_constant * tail.physical_tail**3
    return TransferDecomposition.model_construct(
        time=time,
        physical_center=physical_center,
        physical_tail=tail.physical_tail,
        linear_transfer=linear_transfer,
        quadratic_transfer=quadratic_transfer,
        cubic_transfer=cubic_transfer,
        total_stretching_transfer=linear_transfer + quadratic_transfer + cubic_transfer,
    )


def _transfer_errors(time: PositiveRational) -> ErrorQuintet:
    source_tail = diagnostics._tail_certificate()
    dilation = source_tail.common_dilation
    transfer = _transfer_decomposition(time)
    quadratic = 2 * transfer.physical_center * transfer.physical_tail + transfer.physical_tail**2
    cubic = (
        3 * transfer.physical_center**2 * transfer.physical_tail
        + 3 * transfer.physical_center * transfer.physical_tail**2
        + transfer.physical_tail**3
    )
    return (
        quadratic / 2,
        dilation**2 * quadratic,
        dilation**4 * quadratic,
        dilation**3 * source_tail.lattice_constant * cubic,
        dilation * source_tail.lattice_constant * cubic,
    )


def _primitive_intervals(
    primitives: PrimitiveSeries,
    domain: Interval,
) -> PrimitiveIntervals:
    physical_series = _physical_primitive_series(primitives)
    high = _high_remainders(domain[1])
    transfer = _transfer_errors(domain[1])
    values = tuple(
        _add_intervals(
            _add_intervals(
                _polynomial_interval(series, domain),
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
    return values[0], values[1], values[2], values[3], values[4]


def _diagnostic_intervals(primitives: PrimitiveIntervals) -> tuple[Interval, Interval]:
    energy, enstrophy, palinstrophy, stretching, flux = primitives
    signal = _subtract_intervals(
        _scale_interval(_multiply_intervals(stretching, energy), Fraction(2)),
        _multiply_intervals(flux, enstrophy),
    )
    gamma = _subtract_intervals(
        _multiply_intervals(palinstrophy, signal),
        _multiply_intervals(_square_interval(enstrophy), stretching),
    )
    return signal, gamma


def _p2_interval(primitives: PrimitiveIntervals, cutoff: PositiveInteger) -> Interval:
    return _subtract_intervals(
        _scale_interval(primitives[1], Fraction(cutoff**2)),
        primitives[2],
    )


def _diagnostic_slab(
    name: diagnostics.ChartName,
    domain: Interval,
) -> diagnostics.DiagnosticSlab:
    source = _source_chart(name)
    primitives = _primitive_intervals(source.normalized_primitives, domain)
    signal, gamma = _diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=_high_remainders(domain[1]),
        transfer_errors=_transfer_errors(domain[1]),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=_p2_interval(primitives, source.cutoff),
    )


def _slab_is_positive(slab: diagnostics.DiagnosticSlab) -> bool:
    return all(
        (
            slab.primitives[1][0] > 0,
            slab.primitives[2][0] > 0,
            slab.primitives[3][0] > 0,
            slab.signal[0] > 0,
            slab.gamma[0] > 0,
            slab.p2[0] > 0,
        )
    )


def _adaptive_slab(name: diagnostics.ChartName, domain: Interval) -> AdaptiveSlab:
    return AdaptiveSlab.model_construct(
        source_name=name,
        domain=domain,
        tail=_dynamic_tail(domain[1]),
        enclosure=_diagnostic_slab(name, domain),
    )


def _adaptive_chart(name: diagnostics.ChartName) -> AdaptiveChart:
    source = _source_chart(name)
    return AdaptiveChart(
        source_name=name,
        cutoff=source.cutoff,
        slabs=tuple(_adaptive_slab(name, domain) for domain in COMMON_SLABS),
    )


def _dominant_error(domain: Interval) -> DominantErrorLedger:
    source = _source_chart("high")
    center_stretching = _polynomial_interval(
        _physical_primitive_series(source.normalized_primitives)[3],
        domain,
    )
    high_remainder = _high_remainders(domain[1])[3]
    transfer = _transfer_decomposition(domain[1])
    return DominantErrorLedger.model_construct(
        domain=domain,
        center_stretching=center_stretching,
        high_remainder=high_remainder,
        transfer=transfer,
        certified_lower=(
            center_stretching[0] - high_remainder - transfer.total_stretching_transfer
        ),
        dominant_component="linear actual-state stretching transfer",
    )


@cache
def _certificate_values() -> _CertificateValues:
    return _CertificateValues(
        tail=_dynamic_tail(COMMON_WINDOW[1]),
        charts=(_adaptive_chart("high"), _adaptive_chart("low")),
        rejected_high_slab=_diagnostic_slab("high", REJECTED_EXTENSION),
        dominant_error=_dominant_error(REJECTED_EXTENSION),
    )


@cache
def _certificate() -> AdaptiveTwoCutoffCertificate:
    values = _certificate_values()
    return AdaptiveTwoCutoffCertificate(
        source_locks=_source_locks(),
        common_slabs=COMMON_SLABS,
        common_window=COMMON_WINDOW,
        tail=values.tail,
        charts=values.charts,
        rejected_high_slab=values.rejected_high_slab,
        dominant_error=values.dominant_error,
        nonclaims=NONCLAIMS,
    )


def test_source_locks_and_exact_common_partition() -> None:
    certificate = _certificate()

    assert certificate.source_locks == SourceLocks(
        diagnostics_digest=SOURCE_DIAGNOSTICS_DIGEST,
        b58_proof_digest=SOURCE_B58_PROOF_DIGEST,
        b58_test_digest=SOURCE_B58_TEST_DIGEST,
    )
    assert certificate.common_slabs == COMMON_SLABS
    assert certificate.common_window == COMMON_WINDOW
    assert certificate.tail.horizon == COMMON_WINDOW[1]


def test_every_local_slab_closes_both_positive_cutoff_charts() -> None:
    certificate = _certificate()

    for chart in certificate.charts:
        for adaptive_slab in chart.slabs:
            assert adaptive_slab.tail.horizon == adaptive_slab.domain[1]
            assert adaptive_slab.enclosure == _diagnostic_slab(
                chart.source_name,
                adaptive_slab.domain,
            )
            assert _slab_is_positive(adaptive_slab.enclosure)


def test_immediate_extension_is_rejected_only_by_current_high_t_enclosure() -> None:
    certificate = _certificate()
    rejected = certificate.rejected_high_slab
    dominant = certificate.dominant_error

    assert rejected.domain == REJECTED_EXTENSION
    assert rejected.primitives[3][0] == dominant.certified_lower < 0
    assert all(
        (
            rejected.primitives[1][0] > 0,
            rejected.primitives[2][0] > 0,
            rejected.signal[0] > 0,
            rejected.gamma[0] > 0,
            rejected.p2[0] > 0,
        )
    )
    assert rejected.primitives[1][0] > 0
    assert rejected.primitives[2][0] > 0
    assert rejected.signal[0] > 0
    assert rejected.gamma[0] > 0
    assert rejected.p2[0] > 0
    assert dominant.transfer.linear_transfer > dominant.high_remainder
    assert (
        dominant.transfer.linear_transfer
        > dominant.transfer.quadratic_transfer + dominant.transfer.cubic_transfer
    )
    assert "the rejected extension is certificate insufficiency, not an opposite-sign theorem" in (
        certificate.nonclaims
    )


def test_synchronized_certificate_forgeries_are_rejected() -> None:
    certificate = _certificate()
    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b58_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        AdaptiveTwoCutoffCertificate.model_validate(source_forgery)

    slab_forgery = certificate.model_dump()
    forged_slab = certificate.rejected_high_slab.model_dump()
    forged_primitives = list(certificate.rejected_high_slab.primitives)
    forged_primitives[3] = (
        forged_primitives[3][0] + Fraction(1),
        forged_primitives[3][1] + Fraction(1),
    )
    forged_slab["primitives"] = tuple(forged_primitives)
    forged_slab["signal"], forged_slab["gamma"] = _diagnostic_intervals(
        cast(PrimitiveIntervals, tuple(forged_primitives))
    )
    slab_forgery["rejected_high_slab"] = forged_slab
    with pytest.raises(ValidationError, match="certificate changed"):
        AdaptiveTwoCutoffCertificate.model_validate(slab_forgery)

    transfer_forgery = certificate.dominant_error.model_dump()
    transfer_forgery["transfer"]["linear_transfer"] = (
        certificate.dominant_error.transfer.linear_transfer + Fraction(1)
    )
    transfer_forgery["transfer"]["total_stretching_transfer"] = (
        certificate.dominant_error.transfer.total_stretching_transfer + Fraction(1)
    )
    transfer_forgery["certified_lower"] = certificate.dominant_error.certified_lower - Fraction(1)
    with pytest.raises(ValidationError, match="stretching transfer"):
        DominantErrorLedger.model_validate(transfer_forgery)


def test_proof_records_adaptive_result_and_exact_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "eight exact rational slabs",
        "both cutoffs",
        "`X`, `P`, `T`, `G`, `H_gamma`, and P2 are strictly positive",
        "Gamma_q = P G_q/(X^2 T) > 1",
        "linear actual-state stretching transfer",
        "certificate insufficiency",
        "no `Gamma=1` crossing",
        "no open-ball theorem",
        "no global regularity",
        "Clay problem",
    )

    assert all(phrase in proof for phrase in required_phrases)
