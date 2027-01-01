from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b60_hilbert_stretching_transfer_window as b60
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ChartName = Literal["high", "low"]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B60_PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b60-hilbert-stretching-transfer-window.md"
SOURCE_B60_TEST_PATH = REPOSITORY_ROOT / "tests" / "test_b60_hilbert_stretching_transfer_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b61-adaptive-hilbert-two-cutoff-window.md"
SOURCE_B60_PROOF_DIGEST = "ca02b1d62e14f53eada30a24c9715e33ebfdd69e8814b4015ce2fefb0a0cf83d"
SOURCE_B60_TEST_DIGEST = "5b28fd6d82a9fe758ed475484d89c28994deb606c0987536b93c7524f1f47e62"
NANOSECOND = Fraction(1, 1_000_000_000)
EXTENSION_SLABS: tuple[Interval, ...] = (
    (100 * NANOSECOND, 150 * NANOSECOND),
    (150 * NANOSECOND, 200 * NANOSECOND),
    (200 * NANOSECOND, 250 * NANOSECOND),
    (250 * NANOSECOND, 300 * NANOSECOND),
    (300 * NANOSECOND, 325 * NANOSECOND),
    (325 * NANOSECOND, 330 * NANOSECOND),
    (330 * NANOSECOND, 331 * NANOSECOND),
)
EXTENSION_WINDOW = (100 * NANOSECOND, 331 * NANOSECOND)
COMMON_WINDOW = (2 * NANOSECOND, 331 * NANOSECOND)
REJECTED_EXTENSION = (331 * NANOSECOND, 332 * NANOSECOND)
NONCLAIMS = (
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no statement beyond the certified slab union",
    "the rejected extension is enclosure insufficiency, not an opposite-sign theorem",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b60_proof_digest: Digest
    b60_test_digest: Digest
    b59_proof_digest: Digest
    b59_test_digest: Digest
    b57_diagnostics_digest: Digest
    b58_proof_digest: Digest
    b58_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B57/B58/B59/B60 source bytes changed")
        return self


class TargetedTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    a0: PositiveRational
    z: PositiveRational
    y: PositiveRational
    expansion_remainder: PositiveRational
    linear_stretching_transfer: PositiveRational
    nonlinear_stretching_transfer: PositiveRational
    total_stretching_transfer: PositiveRational

    @model_validator(mode="after")
    def reconstructs_targeted_transfer(self) -> Self:
        if self != _targeted_transfer(self.horizon):
            raise ValueError("the adaptive Hilbert stretching transfer must be reconstructed")
        return self


class AdaptiveSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    transfer: TargetedTransferLedger
    enclosure: diagnostics.DiagnosticSlab

    @model_validator(mode="after")
    def reconstructs_local_slab(self) -> Self:
        if not (Fraction() < self.domain[0] < self.domain[1]):
            raise ValueError("the adaptive Hilbert slab must be positive and ordered")
        if self.transfer.horizon != self.domain[1]:
            raise ValueError("each adaptive Hilbert slab must use its right endpoint")
        if self != _adaptive_slab(self.source_name, self.domain):
            raise ValueError("the adaptive Hilbert slab must be independently reconstructed")
        return self


type SlabSequence = tuple[AdaptiveSlab, ...]


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: SlabSequence

    @model_validator(mode="after")
    def reconstructs_positive_chart(self) -> Self:
        source = b59._source_chart(self.source_name)
        if self.cutoff != source.cutoff:
            raise ValueError("the adaptive Hilbert chart cutoff changed")
        if tuple(slab.domain for slab in self.slabs) != EXTENSION_SLABS:
            raise ValueError("the exact adaptive Hilbert slab schedule changed")
        expected = tuple(_adaptive_slab(self.source_name, domain) for domain in EXTENSION_SLABS)
        if self.slabs != expected:
            raise ValueError("every adaptive Hilbert chart slab must be reconstructed")
        if not all(_slab_is_positive(slab.enclosure) for slab in self.slabs):
            raise ValueError("an accepted adaptive Hilbert slab lost a required sign")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_slabs: tuple[AdaptiveSlab, AdaptiveSlab]


class AdaptiveHilbertTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_domain: Interval
    rejected_slabs: tuple[AdaptiveSlab, AdaptiveSlab]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_adaptive_hilbert_window(self) -> Self:
        source = _source_b60_certificate()
        expected = _certificate_values()
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the adaptive Hilbert theorem source locks changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
            self.rejected_domain,
        ) != (
            source.common_window,
            EXTENSION_SLABS,
            EXTENSION_WINDOW,
            COMMON_WINDOW,
            REJECTED_EXTENSION,
        ):
            raise ValueError("the adaptive Hilbert schedule or boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the adaptive Hilbert extension slabs must be contiguous")
        if (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1]) != EXTENSION_WINDOW:
            raise ValueError("the adaptive Hilbert slab union changed")
        if self.previous_window[1] != self.extension_window[0]:
            raise ValueError("the B60/B61 join must be gap-free")
        if (self.charts, self.rejected_slabs) != (
            expected.charts,
            expected.rejected_slabs,
        ):
            raise ValueError("the adaptive Hilbert two-cutoff certificate changed")
        if tuple(chart.source_name for chart in self.charts) != ("high", "low"):
            raise ValueError("the accepted high and low charts changed order")
        if tuple(slab.source_name for slab in self.rejected_slabs) != ("high", "low"):
            raise ValueError("the rejected high and low slabs changed order")
        high, low = (slab.enclosure for slab in self.rejected_slabs)
        if not _high_rejection_has_exact_boundary(high):
            raise ValueError("the rejected high slab changed its exact sign boundary")
        if not _slab_is_positive(low):
            raise ValueError("the rejected low slab must retain every required positive sign")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the adaptive Hilbert theorem boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    b60_proof_digest = _sha256(SOURCE_B60_PROOF_PATH)
    b60_test_digest = _sha256(SOURCE_B60_TEST_PATH)
    if (b60_proof_digest, b60_test_digest) != (
        SOURCE_B60_PROOF_DIGEST,
        SOURCE_B60_TEST_DIGEST,
    ):
        raise ValueError("the sealed B60 source bytes changed")
    source = b60._certificate()
    return _SourceLockValues(
        b60_proof_digest=b60_proof_digest,
        b60_test_digest=b60_test_digest,
        b59_proof_digest=source.source_locks.b59_proof_digest,
        b59_test_digest=source.source_locks.b59_test_digest,
        b57_diagnostics_digest=source.source_locks.b57_diagnostics_digest,
        b58_proof_digest=source.source_locks.b58_proof_digest,
        b58_test_digest=source.source_locks.b58_test_digest,
    )


@cache
def _source_b60_certificate() -> b60.HilbertStretchingTransferCertificate:
    _source_lock_values()
    return b60._certificate()


@cache
def _targeted_transfer(horizon: PositiveRational) -> TargetedTransferLedger:
    _source_b60_certificate()
    source_tail = diagnostics._tail_certificate()
    dynamic_tail = b59._dynamic_tail(horizon)
    dilation = source_tail.common_dilation
    a0 = source_tail.wiener[2][0]
    z = sum(
        (source_tail.wiener[2][degree] * horizon**degree for degree in range(1, 5)),
        start=Fraction(),
    )
    y = dynamic_tail.normalized_tail
    expansion_remainder = 6 * a0 * z * y + 3 * z**2 * y + 3 * (a0 + z) * y**2 + y**3
    linear_transfer = dilation**3 * b60.K_S_UPPER * y
    nonlinear_transfer = dilation**6 * source_tail.lattice_constant * expansion_remainder
    return TargetedTransferLedger.model_construct(
        horizon=horizon,
        a0=a0,
        z=z,
        y=y,
        expansion_remainder=expansion_remainder,
        linear_stretching_transfer=linear_transfer,
        nonlinear_stretching_transfer=nonlinear_transfer,
        total_stretching_transfer=linear_transfer + nonlinear_transfer,
    )


def _transfer_errors(time: PositiveRational) -> ErrorQuintet:
    generic = b59._transfer_errors(time)
    targeted = _targeted_transfer(time).total_stretching_transfer
    return generic[0], generic[1], generic[2], targeted, generic[4]


def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    physical_series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(domain[1])
    transfer = _transfer_errors(domain[1])
    values = tuple(
        b59._add_intervals(
            b59._add_intervals(
                b59._polynomial_interval(series, domain),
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
    return cast(PrimitiveIntervals, values)


def _diagnostic_slab(name: ChartName, domain: Interval) -> diagnostics.DiagnosticSlab:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, gamma = b59._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=b59._high_remainders(domain[1]),
        transfer_errors=_transfer_errors(domain[1]),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=b59._p2_interval(primitives, source.cutoff),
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


def _high_rejection_has_exact_boundary(slab: diagnostics.DiagnosticSlab) -> bool:
    return all(
        (
            slab.primitives[1][0] > 0,
            slab.primitives[2][0] > 0,
            slab.primitives[3][0] > 0,
            slab.p2[0] > 0,
            slab.signal[0] <= 0 < slab.signal[1],
            slab.gamma[0] <= 0 < slab.gamma[1],
        )
    )


def _adaptive_slab(name: ChartName, domain: Interval) -> AdaptiveSlab:
    return AdaptiveSlab.model_construct(
        source_name=name,
        domain=domain,
        transfer=_targeted_transfer(domain[1]),
        enclosure=_diagnostic_slab(name, domain),
    )


def _adaptive_chart(name: ChartName) -> AdaptiveChart:
    source = b59._source_chart(name)
    return AdaptiveChart(
        source_name=name,
        cutoff=source.cutoff,
        slabs=tuple(_adaptive_slab(name, domain) for domain in EXTENSION_SLABS),
    )


@cache
def _certificate_values() -> _CertificateValues:
    return _CertificateValues(
        charts=(_adaptive_chart("high"), _adaptive_chart("low")),
        rejected_slabs=(
            _adaptive_slab("high", REJECTED_EXTENSION),
            _adaptive_slab("low", REJECTED_EXTENSION),
        ),
    )


@cache
def _certificate() -> AdaptiveHilbertTwoCutoffCertificate:
    source = _source_b60_certificate()
    values = _certificate_values()
    return AdaptiveHilbertTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=values.charts,
        rejected_domain=REJECTED_EXTENSION,
        rejected_slabs=values.rejected_slabs,
        nonclaims=NONCLAIMS,
    )


def test_source_lock_and_gap_free_adaptive_schedule() -> None:
    certificate = _certificate()

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert certificate.previous_window == _source_b60_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert tuple(slab.domain for slab in certificate.charts[0].slabs) == EXTENSION_SLABS
    assert all(left[1] == right[0] for left, right in pairwise(EXTENSION_SLABS))
    assert certificate.common_window == COMMON_WINDOW


def test_every_accepted_slab_closes_both_cutoff_charts() -> None:
    certificate = _certificate()

    for chart in certificate.charts:
        for slab in chart.slabs:
            assert slab.transfer.horizon == slab.domain[1]
            assert slab.enclosure == _diagnostic_slab(chart.source_name, slab.domain)
            assert _slab_is_positive(slab.enclosure)


def test_rejected_extension_has_only_high_g_and_hgamma_enclosure_failures() -> None:
    certificate = _certificate()
    high, low = (slab.enclosure for slab in certificate.rejected_slabs)

    assert high.domain == low.domain == REJECTED_EXTENSION
    assert _high_rejection_has_exact_boundary(high)
    assert _slab_is_positive(low)
    assert "the rejected extension is enclosure insufficiency, not an opposite-sign theorem" in (
        certificate.nonclaims
    )


def test_only_stretching_transfer_is_replaced_at_every_endpoint() -> None:
    certificate = _certificate()

    for chart in certificate.charts:
        for slab in chart.slabs:
            generic = b59._transfer_errors(slab.domain[1])
            targeted = slab.enclosure.transfer_errors
            assert targeted[:3] == generic[:3]
            assert targeted[4] == generic[4]
            assert targeted[3] == slab.transfer.total_stretching_transfer
            assert targeted[3] < generic[3]


def test_synchronized_source_schedule_slab_rejected_and_nonclaim_forgeries_fail() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b60_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        AdaptiveHilbertTwoCutoffCertificate.model_validate(source_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = (
        *certificate.extension_slabs[:-1],
        (certificate.extension_slabs[-1][0], 332 * NANOSECOND),
    )
    schedule_forgery["extension_window"] = (
        certificate.extension_window[0],
        332 * NANOSECOND,
    )
    schedule_forgery["common_window"] = (certificate.common_window[0], 332 * NANOSECOND)
    with pytest.raises(ValidationError, match="schedule or boundary"):
        AdaptiveHilbertTwoCutoffCertificate.model_validate(schedule_forgery)

    slab_forgery = certificate.model_dump()
    forged_chart = certificate.charts[0].model_dump()
    forged_slab = certificate.charts[0].slabs[-1].model_dump()
    forged_enclosure = certificate.charts[0].slabs[-1].enclosure.model_dump()
    forged_primitives = list(certificate.charts[0].slabs[-1].enclosure.primitives)
    forged_primitives[3] = (
        forged_primitives[3][0] + Fraction(1),
        forged_primitives[3][1] + Fraction(1),
    )
    forged_enclosure["primitives"] = tuple(forged_primitives)
    forged_enclosure["signal"], forged_enclosure["gamma"] = b59._diagnostic_intervals(
        cast(PrimitiveIntervals, tuple(forged_primitives))
    )
    forged_enclosure["p2"] = b59._p2_interval(
        cast(PrimitiveIntervals, tuple(forged_primitives)),
        certificate.charts[0].cutoff,
    )
    forged_slab["enclosure"] = forged_enclosure
    forged_chart["slabs"] = (*forged_chart["slabs"][:-1], forged_slab)
    slab_forgery["charts"] = (forged_chart, certificate.charts[1].model_dump())
    with pytest.raises(ValidationError, match="independently reconstructed"):
        AdaptiveHilbertTwoCutoffCertificate.model_validate(slab_forgery)

    rejected_forgery = certificate.model_dump()
    forged_rejected = certificate.rejected_slabs[0].model_dump()
    forged_rejected_enclosure = certificate.rejected_slabs[0].enclosure.model_dump()
    forged_rejected_enclosure["signal"] = (
        certificate.rejected_slabs[0].enclosure.signal[0] - Fraction(1),
        certificate.rejected_slabs[0].enclosure.signal[1] - Fraction(1),
    )
    forged_rejected["enclosure"] = forged_rejected_enclosure
    rejected_forgery["rejected_slabs"] = (
        forged_rejected,
        certificate.rejected_slabs[1].model_dump(),
    )
    with pytest.raises(ValidationError, match="slab products"):
        AdaptiveHilbertTwoCutoffCertificate.model_validate(rejected_forgery)

    nonclaim_forgery = certificate.model_dump()
    nonclaim_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="theorem boundary"):
        AdaptiveHilbertTwoCutoffCertificate.model_validate(nonclaim_forgery)


def test_proof_records_adaptive_hilbert_result_and_exact_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "seven exact rational extension slabs",
        "gap-free",
        "[2e-9,331e-9]",
        "both cutoffs",
        "`X`, `P`, `T`, `G`, `H_gamma`, and P2",
        "only the high-cutoff `G` and `H_gamma` enclosures fail",
        "enclosure insufficiency",
        "not an opposite-sign theorem",
        "no `Gamma=1` crossing",
        "no recurrence",
        "no open-ball theorem",
        "no P1 estimate",
        "no arbitrary-data continuation",
        "no global regularity",
        "Clay problem",
    )

    assert all(phrase in proof for phrase in required_phrases)
