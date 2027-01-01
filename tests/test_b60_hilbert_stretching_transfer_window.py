from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type ExactField = exact.ExactField
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ChartName = Literal["high", "low"]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B59_PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b59-adaptive-two-cutoff-window.md"
SOURCE_B59_TEST_PATH = REPOSITORY_ROOT / "tests" / "test_b59_adaptive_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b60-hilbert-stretching-transfer-window.md"
SOURCE_B59_PROOF_DIGEST = "250dcbcb2fae58052316db13d4234c6fb805375c1148bf8d7cb5d08d6991d2ac"
SOURCE_B59_TEST_DIGEST = "9d523d0e3be40b1ff113b34364d97e816ce61c5779a03bab9d52d2acde2faf9b"
EXPECTED_C0_DIGEST = "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608"
EXPECTED_GRADIENT_SUPPORT = 606
EXPECTED_GRADIENT_DIGEST = "1adbab064ffac9242d8dc1347442af6e81db2b61cd2c053ff6cb7fcf60898277"
EXPECTED_K_SQUARED = Fraction(
    14363474776669962399764464426099006860993938618929703075962774782610013744570157740379404285547364119847420518239254579416231833884464208830730224539252205806821430770322975221173544185145943632584064209604214561075021169377439232195413890174201176904826125189324054796907370061359960064671134020232131388927947240317801177622386167700924653377388570461471570696233991534994988795907855356351927048646316808810557547800000433017883516136900907749804083725551202321955972917566482832871043278849951368209265019811236299640322610294409897048117492959239643369331177808176,
    284942819205754668719794197331066009139754297190284043345350762448159347929843148236895711478852751590840301334330543123884213180741710611062292270370032285801704668945378052994653152646566484085740032972010522501347522932814027185308848203694115953465668697256967111452594487706802005731055261374137775307329912456820076642231800445573188472846102745340716451176508489585631809351306196163542839858141866942059263680018553621288761204706536962527621765841730761738093773747084528431815143817787350878840743812352204135409168487909168284885725,
)
K_S_UPPER = 7_099_878_220_263
EXTENSION_RIGHT = Fraction(1, 10_000_000)
EXTENSION_DOMAIN = (b59.COMMON_WINDOW[1], EXTENSION_RIGHT)
COMMON_WINDOW = (b59.COMMON_WINDOW[0], EXTENSION_RIGHT)
NONCLAIMS = (
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no statement beyond the certified slab union",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b59_proof_digest: Digest
    b59_test_digest: Digest
    b57_diagnostics_digest: Digest
    b58_proof_digest: Digest
    b58_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B57/B58/B59 source bytes changed")
        return self


class _GradientValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    c0_digest: Digest
    support_count: PositiveInteger
    gradient_digest: Digest
    k_s_squared: PositiveRational
    k_s_upper: PositiveInteger


class GradientLedger(_GradientValues):
    @model_validator(mode="after")
    def reconstructs_hilbert_dual_constant(self) -> Self:
        if self.model_dump() != _gradient_values().model_dump():
            raise ValueError("the Hilbert stretching-gradient ledger changed")
        return self


class HilbertTransferLedger(BaseModel):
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
        if self != _hilbert_transfer(self.horizon):
            raise ValueError("the Hilbert stretching transfer must be reconstructed")
        return self


class ExtensionSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    enclosure: diagnostics.DiagnosticSlab

    @model_validator(mode="after")
    def reconstructs_extension(self) -> Self:
        if self.domain != EXTENSION_DOMAIN:
            raise ValueError("the Hilbert extension domain changed")
        if self != _extension_slab(self.source_name):
            raise ValueError("the Hilbert extension slab must be reconstructed")
        if not _slab_is_positive(self.enclosure):
            raise ValueError("the Hilbert extension lost a required positive sign")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    transfer: HilbertTransferLedger
    charts: tuple[ExtensionSlab, ExtensionSlab]


class HilbertStretchingTransferCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    gradient: GradientLedger
    previous_window: Interval
    extension_domain: Interval
    common_window: Interval
    transfer: HilbertTransferLedger
    charts: tuple[ExtensionSlab, ExtensionSlab]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_joined_window(self) -> Self:
        source = _source_b59_certificate()
        expected = _certificate_values()
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the theorem source locks changed")
        if self.gradient.model_dump() != _gradient_values().model_dump():
            raise ValueError("the theorem gradient ledger changed")
        if (self.previous_window, self.extension_domain, self.common_window) != (
            source.common_window,
            EXTENSION_DOMAIN,
            COMMON_WINDOW,
        ):
            raise ValueError("the joined common window changed")
        if self.previous_window[1] != self.extension_domain[0]:
            raise ValueError("the B59/B60 window join must be gap-free")
        if (self.transfer, self.charts) != (expected.transfer, expected.charts):
            raise ValueError("the Hilbert extension certificate changed")
        if tuple(chart.source_name for chart in self.charts) != ("high", "low"):
            raise ValueError("the high and low extension charts changed order")
        if not all(_slab_is_positive(chart.enclosure) for chart in self.charts):
            raise ValueError("a required two-cutoff extension sign failed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the Hilbert extension theorem boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    b59_proof_digest = _sha256(SOURCE_B59_PROOF_PATH)
    b59_test_digest = _sha256(SOURCE_B59_TEST_PATH)
    if (b59_proof_digest, b59_test_digest) != (
        SOURCE_B59_PROOF_DIGEST,
        SOURCE_B59_TEST_DIGEST,
    ):
        raise ValueError("the sealed B59 source bytes changed")
    source = b59._certificate()
    return _SourceLockValues(
        b59_proof_digest=b59_proof_digest,
        b59_test_digest=b59_test_digest,
        b57_diagnostics_digest=source.source_locks.diagnostics_digest,
        b58_proof_digest=source.source_locks.b58_proof_digest,
        b58_test_digest=source.source_locks.b58_test_digest,
    )


@cache
def _source_b59_certificate() -> b59.AdaptiveTwoCutoffCertificate:
    _source_lock_values()
    return b59._certificate()


@cache
def _normalized_c0() -> ExactField:
    source_tail = diagnostics._tail_certificate()
    c0 = tail_generator._coefficients((tail_generator._initial(),))[0]
    digest = tail_generator._field_digest(c0)
    if digest != EXPECTED_C0_DIGEST or digest != source_tail.field_digests[0]:
        raise ValueError("the canonical normalized c0 field changed")
    return c0


@cache
def _stretching_gradient() -> ExactField:
    gradient = moving._stretching_gradient(_normalized_c0())
    if (
        len(gradient),
        tail_generator._field_digest(gradient),
    ) != (
        EXPECTED_GRADIENT_SUPPORT,
        EXPECTED_GRADIENT_DIGEST,
    ):
        raise ValueError("the exact stretching gradient changed")
    return gradient


def _weighted_gradient() -> ExactField:
    dilation = tail_generator.COMMON_DILATION
    return {
        mode: exact._vector_scale(
            value,
            (
                Fraction(
                    exact._mode_squared(mode) * dilation**2,
                    dilation**2 + exact._mode_squared(mode),
                ),
                Fraction(),
            ),
        )
        for mode, value in _stretching_gradient().items()
    }


@cache
def _gradient_values() -> _GradientValues:
    c0 = _normalized_c0()
    gradient = _stretching_gradient()
    k_s_squared = jet._l2_inner(_weighted_gradient(), _weighted_gradient())
    if k_s_squared != EXPECTED_K_SQUARED:
        raise ValueError("the exact Hilbert dual norm changed")
    if not ((K_S_UPPER - 1) ** 2 < k_s_squared <= K_S_UPPER**2):
        raise ValueError("the integer Hilbert dual ceiling is not strict")
    return _GradientValues(
        c0_digest=tail_generator._field_digest(c0),
        support_count=len(gradient),
        gradient_digest=tail_generator._field_digest(gradient),
        k_s_squared=k_s_squared,
        k_s_upper=K_S_UPPER,
    )


@cache
def _hilbert_transfer(horizon: PositiveRational) -> HilbertTransferLedger:
    if horizon != EXTENSION_RIGHT:
        raise ValueError("the Hilbert transfer is frozen at the B60 endpoint")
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
    linear_transfer = dilation**3 * K_S_UPPER * y
    nonlinear_transfer = dilation**6 * source_tail.lattice_constant * expansion_remainder
    return HilbertTransferLedger.model_construct(
        horizon=horizon,
        a0=a0,
        z=z,
        y=y,
        expansion_remainder=expansion_remainder,
        linear_stretching_transfer=linear_transfer,
        nonlinear_stretching_transfer=nonlinear_transfer,
        total_stretching_transfer=linear_transfer + nonlinear_transfer,
    )


def _transfer_errors() -> ErrorQuintet:
    generic = b59._transfer_errors(EXTENSION_RIGHT)
    targeted = _hilbert_transfer(EXTENSION_RIGHT).total_stretching_transfer
    return generic[0], generic[1], generic[2], targeted, generic[4]


def _primitive_intervals(name: ChartName) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    physical_series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(EXTENSION_RIGHT)
    transfer = _transfer_errors()
    values = tuple(
        b59._add_intervals(
            b59._add_intervals(
                b59._polynomial_interval(series, EXTENSION_DOMAIN),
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


def _diagnostic_slab(name: ChartName) -> diagnostics.DiagnosticSlab:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name)
    signal, gamma = b59._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=EXTENSION_DOMAIN,
        high_remainders=b59._high_remainders(EXTENSION_RIGHT),
        transfer_errors=_transfer_errors(),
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


def _extension_slab(name: ChartName) -> ExtensionSlab:
    return ExtensionSlab.model_construct(
        source_name=name,
        domain=EXTENSION_DOMAIN,
        enclosure=_diagnostic_slab(name),
    )


@cache
def _certificate_values() -> _CertificateValues:
    return _CertificateValues(
        transfer=_hilbert_transfer(EXTENSION_RIGHT),
        charts=(_extension_slab("high"), _extension_slab("low")),
    )


@cache
def _certificate() -> HilbertStretchingTransferCertificate:
    source = _source_b59_certificate()
    values = _certificate_values()
    return HilbertStretchingTransferCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        gradient=GradientLedger.model_validate(_gradient_values().model_dump()),
        previous_window=source.common_window,
        extension_domain=EXTENSION_DOMAIN,
        common_window=COMMON_WINDOW,
        transfer=values.transfer,
        charts=values.charts,
        nonclaims=NONCLAIMS,
    )


def test_sealed_sources_and_exact_gradient_are_reconstructed() -> None:
    certificate = _certificate()

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert certificate.gradient.c0_digest == EXPECTED_C0_DIGEST
    assert certificate.gradient.support_count == EXPECTED_GRADIENT_SUPPORT
    assert certificate.gradient.gradient_digest == EXPECTED_GRADIENT_DIGEST
    assert certificate.gradient.k_s_squared == EXPECTED_K_SQUARED
    assert (K_S_UPPER - 1) ** 2 < EXPECTED_K_SQUARED <= K_S_UPPER**2


def test_gradient_represents_the_hilbert_dual_and_physical_scaling() -> None:
    c0 = _normalized_c0()
    gradient = _stretching_gradient()
    direction = moving._complete_directions(c0)[0]
    action = moving._stretching_derivative(c0, direction)
    assert action == moving._inner(gradient, direction)

    dilation = tail_generator.COMMON_DILATION
    hilbert_direction = {
        mode: exact._vector_scale(
            value,
            (
                1 + Fraction(exact._mode_squared(mode), dilation**2),
                Fraction(),
            ),
        )
        for mode, value in direction.items()
    }
    assert action**2 <= EXPECTED_K_SQUARED * jet._l2_inner(
        hilbert_direction,
        hilbert_direction,
    )

    witness = moving._add(c0, tail_generator._scale(direction, Fraction(1, 100)))
    physical_witness = tail_generator._scale(witness, Fraction(dilation))
    stretching = moving._real(exact._stretching(witness))
    physical_stretching = moving._real(exact._stretching(physical_witness))
    normalized_tau = stretching / dilation
    assert physical_stretching == dilation**3 * stretching
    assert dilation**4 * normalized_tau == dilation**3 * stretching


def test_targeted_transfer_replaces_only_stretching_and_closes() -> None:
    certificate = _certificate()
    generic = b59._transfer_errors(EXTENSION_RIGHT)
    targeted = _transfer_errors()

    assert targeted[:3] == generic[:3]
    assert targeted[4] == generic[4]
    assert targeted[3] == certificate.transfer.total_stretching_transfer
    assert targeted[3] < generic[3]
    for chart in certificate.charts:
        assert _slab_is_positive(chart.enclosure)


def test_extension_joins_b59_without_a_gap_and_records_all_margins() -> None:
    certificate = _certificate()
    source = _source_b59_certificate()

    assert certificate.previous_window == source.common_window
    assert certificate.previous_window[1] == certificate.extension_domain[0]
    assert certificate.common_window == (
        source.common_window[0],
        certificate.extension_domain[1],
    )
    for chart in certificate.charts:
        slab = chart.enclosure
        assert all(
            value > 0
            for value in (
                slab.primitives[1][0],
                slab.primitives[2][0],
                slab.primitives[3][0],
                slab.signal[0],
                slab.gamma[0],
                slab.p2[0],
            )
        )


def test_synchronized_source_gradient_transfer_slab_and_join_forgeries_fail() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b59_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        HilbertStretchingTransferCertificate.model_validate(source_forgery)

    gradient_forgery = certificate.gradient.model_dump()
    gradient_forgery["k_s_squared"] = certificate.gradient.k_s_squared + Fraction(1)
    with pytest.raises(ValidationError, match="gradient ledger"):
        GradientLedger.model_validate(gradient_forgery)

    transfer_forgery = certificate.transfer.model_dump()
    transfer_forgery["linear_stretching_transfer"] = (
        certificate.transfer.linear_stretching_transfer + Fraction(1)
    )
    transfer_forgery["total_stretching_transfer"] = (
        certificate.transfer.total_stretching_transfer + Fraction(1)
    )
    with pytest.raises(ValidationError, match="must be reconstructed"):
        HilbertTransferLedger.model_validate(transfer_forgery)

    slab_forgery = certificate.model_dump()
    forged_chart = certificate.charts[0].model_dump()
    forged_enclosure = certificate.charts[0].enclosure.model_dump()
    forged_primitives = list(certificate.charts[0].enclosure.primitives)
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
        certificate.charts[0].enclosure.cutoff,
    )
    forged_chart["enclosure"] = forged_enclosure
    slab_forgery["charts"] = (forged_chart, certificate.charts[1].model_dump())
    with pytest.raises(ValidationError, match="extension slab"):
        HilbertStretchingTransferCertificate.model_validate(slab_forgery)

    join_forgery = certificate.model_dump()
    join_forgery["common_window"] = (
        certificate.common_window[0],
        certificate.common_window[1] + Fraction(1, 10**20),
    )
    with pytest.raises(ValidationError, match="common window"):
        HilbertStretchingTransferCertificate.model_validate(join_forgery)


def test_proof_records_hilbert_extension_and_exact_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "606-mode stretching gradient",
        "T(L_c v)=L_c^3 S(v)",
        "Hilbert dual",
        "[55e-9,1e-7]",
        "gap-free",
        "`X`, `P`, `T`, `G`, `H_gamma`, and P2",
        "no `Gamma=1` crossing",
        "no recurrence",
        "no open-ball theorem",
        "no P1 estimate",
        "no arbitrary-data continuation",
        "no global regularity",
        "Clay problem",
    )

    assert all(phrase in proof for phrase in required_phrases)
