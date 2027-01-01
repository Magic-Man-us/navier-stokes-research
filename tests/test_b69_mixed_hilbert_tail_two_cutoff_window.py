from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b68_analytic_quartic_stretching_two_cutoff_window as b68
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ChartName = Literal["high", "low"]
type VertexBits = tuple[Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1]]
type DegreeTerms = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]
type LinearTerms = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B68_PROOF_PATH = (
    REPOSITORY_ROOT / "proofs/b68-analytic-quartic-stretching-two-cutoff-window.md"
)
SOURCE_B68_TEST_PATH = (
    REPOSITORY_ROOT / "tests/test_b68_analytic_quartic_stretching_two_cutoff_window.py"
)
PROOF_PATH = REPOSITORY_ROOT / "proofs/b69-mixed-hilbert-tail-two-cutoff-window.md"
SOURCE_B68_PROOF_DIGEST: Digest = "8c5281dd5ad0098a76328e5274dc9934bfe73154f859937504e725f10aafc079"
SOURCE_B68_TEST_DIGEST: Digest = "0eacbeb1052e818b33f60e720e3c337e6a1a777e5178119b18d130e5c7bed7bd"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
BOOTSTRAP_GRID_STEP: PositiveRational = Fraction(1, 10**21)
EXTENSION_WINDOW: Interval = (
    Fraction(3_637_481_262_365_085, 10**21),
    Fraction(5_967_410_282_212_458, 10**21),
)
EXTENSION_SLABS: tuple[Interval] = (EXTENSION_WINDOW,)
COMMON_WINDOW: Interval = (b68.COMMON_WINDOW[0], EXTENSION_WINDOW[1])
ENDPOINT_DOMAIN: Interval = (EXTENSION_WINDOW[1], EXTENSION_WINDOW[1])
FIRST_REJECTED_HORIZON: PositiveRational = EXTENSION_WINDOW[1] + BOOTSTRAP_GRID_STEP
FIRST_REJECTED_DOMAIN: Interval = (EXTENSION_WINDOW[1], FIRST_REJECTED_HORIZON)
EXPECTED_CENTER_HIGH_DIGEST: Digest = (
    "f6139dc4a031e93fd6f88b6128250b4eab156d851a9229719502176f38eb0cde"
)
EXPECTED_CENTER_TERMS_DIGEST: Digest = (
    "e414ece82250eb697d64424fb9facaf4dea909f5b9fd2a698577318e859b03bf"
)
EXPECTED_TRANSFER_DIGEST: Digest = (
    "ac94d65963cf50e9281af3e3b4187cafceca09fa9ab396c938d5f2a5d6373a3a"
)
EXPECTED_TRANSFER_PARTS_DIGEST: Digest = (
    "4f4c614822f51606c3dc87ead672ce862ed6c582f11e9cedd06aab64fb6c938d"
)
EXPECTED_SLAB_MINIMUM_DIGESTS: tuple[Digest, Digest] = (
    "aab2e2fa0efe450b7ea2d6debaad150c28e13eacc31ee76559523423a2426436",
    "298ea94369eb0429b45c8122a41f8819e65cce90506528ff51f3872e601e455f",
)
EXPECTED_SLAB_CORNER_DIGESTS: tuple[Digest, Digest] = (
    "d468756adc1637e7754a970cecbc6c585e36e9cc41cd54e251ee1d80b38181bf",
    "e96452333e7b7db40be53b2dfc2a3105f1f6054fe4f6eda09068fe9101482982",
)
EXPECTED_SLAB_MARGIN_DIGESTS: tuple[Digest, Digest] = (
    "d476cfebac8caff34c9d2ef768b1d5a3294be53d1f4a798298500ddc862b5a24",
    "2010bba469c7707fecf8f7c5a5b4524278cd00717862399262a61c970f65a49f",
)
EXPECTED_POINT_MINIMUM_DIGESTS: tuple[Digest, Digest] = (
    "0be1125d9789f6f0c3cde6845fa2d941747981801517e311d9ef0a5ceee0d54f",
    "4d670b3b015a6329cdc3146cfb6e8c3e3471e209f72a57795aeef398a0eeeaf8",
)
EXPECTED_POINT_CORNER_DIGESTS: tuple[Digest, Digest] = (
    "349f56e373e238fd4a20feb00dd68bf1f017b228af3ab8ccec200028d497cd59",
    "19f0982c8c84239069c1f260f724ca33cd2391efd1619790708094564450872f",
)
EXPECTED_POINT_MARGIN_DIGESTS: tuple[Digest, Digest] = (
    "c674937e94c3e4a2efc6bf1246fc539d266912f9373c5b38f4472f21f7d060f0",
    "f1f8526c1c22f9b0709b910ee644880074411bec50b30cd7daf1bc1eca86926d",
)
EXPECTED_THRESHOLD_DIGEST: Digest = (
    "d4aefda968a2f3b8de38649c8dd3b81ae07ae6255a000a1fedf821898b722d4c"
)
EXPECTED_ACCEPTED_TAIL_DIGEST: Digest = (
    "ec0cc2eeb2bcb93dc39cc725577e6ccfd72e541421710ab5711f654c4eac2395"
)
EXPECTED_ACCEPTED_DENOMINATOR_DIGEST: Digest = (
    "1e53a8d6042bc7ceb8866de2024c9e0c4fc81b8561e1738c46d8e312cf2c036d"
)
EXPECTED_REJECTED_TAIL_DIGEST: Digest = (
    "0441d4564b855763821ee3beb634a0fe29d395330c38b1c2eb23beb08053f24e"
)
EXPECTED_REJECTED_DENOMINATOR_DIGEST: Digest = (
    "2c69d0c125e405ad1bc8eae746894dab572fbdce9c1c458e7a4060e440949723"
)
NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the next bootstrap-grid failure is not a primitive-sign or opposite-sign theorem",
    "no continuum-optimal endpoint or result beyond the frozen grid is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _SourceFileLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b68_proof_digest: Digest
    b68_test_digest: Digest


class _SourceLockValues(_SourceFileLockValues):
    b67_proof_digest: Digest
    b67_test_digest: Digest
    b66_proof_digest: Digest
    b66_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B68 source bytes or transitive certificate changed")
        return self


class MixedHilbertLemmaLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    multiplier_constant: Literal[1]
    center_two_tail_factor: PositiveRational
    center_high_factor: PositiveRational
    retained_ordered_triples: Literal[90]
    full_ordered_triples: Literal[125]
    fixed_mode_shift_isometry: Literal[True]
    finite_field_density_extension: Literal[True]
    zero_mode_deleted_after_signed_sum: Literal[True]

    @model_validator(mode="after")
    def reconstructs_mixed_lemma(self) -> Self:
        if self != _mixed_lemma_values():
            raise ValueError("the exact mixed Wiener-adapted lemma changed")
        return self


class CenterHighLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    degree_terms: DegreeTerms
    retained_ordered_triples: Literal[90]
    total_stretching_high: PositiveRational
    previous_stretching_high: PositiveRational
    improvement: PositiveRational
    total_digest: Digest
    degree_terms_digest: Digest

    @model_validator(mode="after")
    def reconstructs_center_high(self) -> Self:
        if self != _center_high(self.horizon):
            raise ValueError("the exact degree-five-and-higher center bound changed")
        return self


class MixedTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    normalized_tail: PositiveRational
    center_radius: PositiveRational
    q_gt3_plain: PositiveRational
    linear_terms: LinearTerms
    one_tail: PositiveRational
    center_two_tail: PositiveRational
    pure_three_tail: PositiveRational
    total_stretching_transfer: PositiveRational
    b68_stretching_transfer: PositiveRational
    improvement: PositiveRational
    total_digest: Digest
    parts_digest: Digest
    exact_b68_difference_identity: Literal[True]

    @model_validator(mode="after")
    def reconstructs_mixed_transfer(self) -> Self:
        if self != _mixed_transfer(self.horizon):
            raise ValueError("the exact mixed Hilbert tail transfer changed")
        return self


class GateMargins(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    x: PositiveRational
    p: PositiveRational
    t: PositiveRational
    g: PositiveRational
    h_gamma: PositiveRational
    p2: PositiveRational
    digest: Digest

    @model_validator(mode="after")
    def reconstructs_gate_margins(self) -> Self:
        if self != _margin_values(self.source_name, self.domain):
            raise ValueError("the exact B69 sign margins changed")
        return self


class VertexLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    primitive_box: PrimitiveIntervals
    corner_values: tuple[Rational, ...]
    minimum: PositiveRational
    minimum_digest: Digest
    corner_digest: Digest
    minimizing_index: Annotated[int, Field(ge=0, lt=32)]
    minimizing_vertex: VertexBits

    @model_validator(mode="after")
    def reconstructs_vertex_minimum(self) -> Self:
        if self != _vertex_values(self.source_name, self.domain):
            raise ValueError("the accepted B69 vertex minimum changed")
        return self


class MixedSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    center_high: CenterHighLedger
    stretching_transfer: MixedTransferLedger
    enclosure: diagnostics.DiagnosticSlab
    vertices: VertexLedger
    margins: GateMargins

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _mixed_slab(self.source_name, self.domain) or not _accepted_slab(self):
            raise ValueError("the B69 mixed-Hilbert slab is not exactly certified")
        return self


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: tuple[MixedSlab]
    endpoint: MixedSlab

    @model_validator(mode="after")
    def reconstructs_adaptive_chart(self) -> Self:
        if self != _adaptive_chart(self.source_name):
            raise ValueError("the exact B69 two-cutoff chart changed")
        return self


class BootstrapProbe(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    threshold: PositiveRational
    mixing_cap: PositiveRational
    forcing: PositiveRational
    denominator: PositiveRational
    normalized_tail: PositiveRational
    normalized_tail_digest: Digest
    denominator_digest: Digest

    @model_validator(mode="after")
    def reconstructs_raw_probe(self) -> Self:
        if self != _bootstrap_probe(self.horizon):
            raise ValueError("the exact raw B57 bootstrap probe changed")
        return self


class BootstrapTruthBoundary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    grid_step: PositiveRational
    adjacent_domain: Interval
    accepted_endpoint: BootstrapProbe
    first_rejected_grid_probe: BootstrapProbe
    threshold_digest: Digest
    accepted_below_threshold: Literal[True]
    first_probe_reaches_threshold: Literal[True]
    denominators_positive: Literal[True]
    primitive_boxes_assessed: Literal[False]
    all_sign_gates_assessed: Literal[False]
    h_gamma_assessed: Literal[False]
    opposite_sign_claimed: Literal[False]
    continuum_optimality_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_truth_boundary(self) -> Self:
        if self != _truth_boundary_values():
            raise ValueError("the exact B69 bootstrap truth boundary changed")
        return self


class MixedHilbertTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    lemma: MixedHilbertLemmaLedger
    previous_window: Interval
    extension_slabs: tuple[Interval]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    truth_boundary: BootstrapTruthBoundary
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_mixed_hilbert_window(self) -> Self:
        source = _source_b68_certificate()
        expected_charts = cast(
            tuple[AdaptiveChart, AdaptiveChart],
            tuple(_adaptive_chart(name) for name in CHART_NAMES),
        )
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the B69 source locks changed")
        if self.lemma != _mixed_lemma_values():
            raise ValueError("the B69 mixed lemma changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
        ) != (source.common_window, EXTENSION_SLABS, EXTENSION_WINDOW, COMMON_WINDOW):
            raise ValueError("the B69 schedule or theorem boundary changed")
        if EXTENSION_SLABS != (EXTENSION_WINDOW,):
            raise ValueError("the one-slab B69 schedule changed")
        if source.common_window[1] != EXTENSION_WINDOW[0] or self.charts != expected_charts:
            raise ValueError("the B68/B69 join or two-cutoff charts changed")
        if self.truth_boundary != _truth_boundary_values():
            raise ValueError("the B69 endpoint classification changed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B69 nonclaims changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    payload = "".join(f"{value.numerator}/{value.denominator}\n" for value in values)
    return hashlib.sha256(payload.encode()).hexdigest()


@cache
def _source_file_lock_values() -> _SourceFileLockValues:
    proof_digest = _sha256(SOURCE_B68_PROOF_PATH)
    test_digest = _sha256(SOURCE_B68_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B68_PROOF_DIGEST, SOURCE_B68_TEST_DIGEST):
        raise ValueError("the sealed B68 source bytes changed")
    return _SourceFileLockValues(
        b68_proof_digest=proof_digest,
        b68_test_digest=test_digest,
    )


@cache
def _source_b68_certificate() -> b68.AnalyticQuarticTwoCutoffCertificate:
    _source_file_lock_values()
    return b68._certificate()


@cache
def _source_lock_values() -> _SourceLockValues:
    files = _source_file_lock_values()
    source = _source_b68_certificate()
    return _SourceLockValues(
        b68_proof_digest=files.b68_proof_digest,
        b68_test_digest=files.b68_test_digest,
        b67_proof_digest=source.source_locks.b67_proof_digest,
        b67_test_digest=source.source_locks.b67_test_digest,
        b66_proof_digest=source.source_locks.b66_proof_digest,
        b66_test_digest=source.source_locks.b66_test_digest,
    )


@cache
def _mixed_lemma_values() -> MixedHilbertLemmaLedger:
    return MixedHilbertLemmaLedger.model_construct(
        multiplier_constant=1,
        center_two_tail_factor=Fraction(1, 2),
        center_high_factor=Fraction(1, 6),
        retained_ordered_triples=90,
        full_ordered_triples=125,
        fixed_mode_shift_isometry=True,
        finite_field_density_extension=True,
        zero_mode_deleted_after_signed_sum=True,
    )


@cache
def _center_high(horizon: PositiveRational) -> CenterHighLedger:
    source = diagnostics._tail_certificate()
    moments = b68._q4_values().moments
    degree_terms = cast(
        DegreeTerms,
        tuple(
            sum(
                (
                    moments[left] * moments[middle] * moments[right]
                    for left in range(5)
                    for middle in range(5)
                    for right in range(5)
                    if left + middle + right == degree
                ),
                start=Fraction(),
            )
            * horizon**degree
            for degree in range(5, 13)
        ),
    )
    total = source.common_dilation**6 * sum(degree_terms, start=Fraction()) / 6
    previous = b59._high_remainders(horizon)[3]
    retained_ordered_triples = sum(
        left + middle + right >= 5 for left in range(5) for middle in range(5) for right in range(5)
    )
    if retained_ordered_triples != 90:
        raise ValueError("the B69 ordered center partition changed")
    ledger = CenterHighLedger.model_construct(
        horizon=horizon,
        degree_terms=degree_terms,
        retained_ordered_triples=90,
        total_stretching_high=total,
        previous_stretching_high=previous,
        improvement=previous - total,
        total_digest=_fraction_digest(total),
        degree_terms_digest=_fractions_digest(degree_terms),
    )
    if horizon == EXTENSION_WINDOW[1] and (
        ledger.total_digest,
        ledger.degree_terms_digest,
    ) != (EXPECTED_CENTER_HIGH_DIGEST, EXPECTED_CENTER_TERMS_DIGEST):
        raise ValueError("the frozen B69 center-high fingerprints changed")
    if total >= previous or ledger.retained_ordered_triples != 90:
        raise ValueError("the B69 center-high improvement did not close")
    return ledger


@cache
def _mixed_transfer(horizon: PositiveRational) -> MixedTransferLedger:
    source = diagnostics._tail_certificate()
    previous = b68._analytic_one_tail_transfer(horizon)
    normalized_tail = b59._dynamic_tail(horizon).normalized_tail
    moments = b68._q4_values().moments
    center_radius = sum(
        (moment * horizon**degree for degree, moment in enumerate(moments)),
        start=Fraction(),
    )
    q_gt3_plain = b68._q_gt3_plain(horizon)
    linear_terms: LinearTerms = (
        previous.g0_linear,
        previous.g1_linear,
        previous.g2_linear,
        previous.g3_linear,
    )
    one_tail = source.common_dilation**6 * Fraction(1, 2) * q_gt3_plain * normalized_tail
    center_two_tail = (
        source.common_dilation**6 * Fraction(1, 2) * center_radius * normalized_tail**2
    )
    pure_three_tail = source.common_dilation**6 * source.lattice_constant * normalized_tail**3
    parts = (*linear_terms, one_tail, center_two_tail, pure_three_tail)
    total = sum(parts, start=Fraction())
    expected_from_b68 = (
        previous.total_stretching_transfer
        - source.common_dilation**6
        * (3 * source.lattice_constant - Fraction(1, 2))
        * center_radius
        * normalized_tail**2
    )
    if total != expected_from_b68:
        raise ValueError("the exact B68/B69 transfer identity changed")
    ledger = MixedTransferLedger.model_construct(
        horizon=horizon,
        normalized_tail=normalized_tail,
        center_radius=center_radius,
        q_gt3_plain=q_gt3_plain,
        linear_terms=linear_terms,
        one_tail=one_tail,
        center_two_tail=center_two_tail,
        pure_three_tail=pure_three_tail,
        total_stretching_transfer=total,
        b68_stretching_transfer=previous.total_stretching_transfer,
        improvement=previous.total_stretching_transfer - total,
        total_digest=_fraction_digest(total),
        parts_digest=_fractions_digest(parts),
        exact_b68_difference_identity=True,
    )
    if horizon == EXTENSION_WINDOW[1] and (
        ledger.total_digest,
        ledger.parts_digest,
    ) != (EXPECTED_TRANSFER_DIGEST, EXPECTED_TRANSFER_PARTS_DIGEST):
        raise ValueError("the frozen B69 mixed-transfer fingerprints changed")
    if total >= previous.total_stretching_transfer:
        raise ValueError("the B69 mixed-transfer improvement did not close")
    return ledger


def _high_remainders(horizon: PositiveRational) -> ErrorQuintet:
    previous = b59._high_remainders(horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        _center_high(horizon).total_stretching_high,
        previous[4],
    )


def _transfer_errors(name: ChartName, horizon: PositiveRational) -> ErrorQuintet:
    previous = b68._transfer_errors(name, horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        _mixed_transfer(horizon).total_stretching_transfer,
        previous[4],
    )


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = _high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
    return cast(
        PrimitiveIntervals,
        tuple(
            b59._add_intervals(
                b59._add_intervals(
                    b59._polynomial_interval(row, domain),
                    (-high_error, high_error),
                ),
                (-transfer_error, transfer_error),
            )
            for row, high_error, transfer_error in zip(series, high, transfer, strict=True)
        ),
    )


@cache
def _diagnostic_slab(name: ChartName, domain: Interval) -> diagnostics.DiagnosticSlab:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, gamma = b59._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=_high_remainders(domain[1]),
        transfer_errors=_transfer_errors(name, domain[1]),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=b59._p2_interval(primitives, source.cutoff),
    )


def _expected_digests(name: ChartName, domain: Interval) -> tuple[Digest, Digest, Digest]:
    chart_index = CHART_NAMES.index(name)
    if domain == EXTENSION_WINDOW:
        return (
            EXPECTED_SLAB_MINIMUM_DIGESTS[chart_index],
            EXPECTED_SLAB_CORNER_DIGESTS[chart_index],
            EXPECTED_SLAB_MARGIN_DIGESTS[chart_index],
        )
    if domain == ENDPOINT_DOMAIN:
        return (
            EXPECTED_POINT_MINIMUM_DIGESTS[chart_index],
            EXPECTED_POINT_CORNER_DIGESTS[chart_index],
            EXPECTED_POINT_MARGIN_DIGESTS[chart_index],
        )
    raise ValueError("the B69 vertex domain is outside the frozen schedule")


@cache
def _vertex_values(name: ChartName, domain: Interval) -> VertexLedger:
    primitives = _primitive_intervals(name, domain)
    if primitives[3][0] <= 0:
        raise ValueError("the B65 vertex lemma requires a positive T lower bound")
    corners = b65._corner_values(primitives)
    minimum = min(corners)
    index = corners.index(minimum)
    ledger = VertexLedger.model_construct(
        source_name=name,
        domain=domain,
        primitive_box=primitives,
        corner_values=corners,
        minimum=minimum,
        minimum_digest=_fraction_digest(minimum),
        corner_digest=b65._corner_digest(corners),
        minimizing_index=index,
        minimizing_vertex=b65.VERTEX_BITS[index],
    )
    expected_minimum, expected_corners, _ = _expected_digests(name, domain)
    if len(corners) != 32 or (
        ledger.minimum_digest,
        ledger.corner_digest,
    ) != (expected_minimum, expected_corners):
        raise ValueError("the frozen B69 vertex fingerprint changed")
    return ledger


@cache
def _margin_values(name: ChartName, domain: Interval) -> GateMargins:
    slab = _diagnostic_slab(name, domain)
    corners = b65._corner_values(slab.primitives)
    values = (
        slab.primitives[1][0],
        slab.primitives[2][0],
        slab.primitives[3][0],
        slab.signal[0],
        min(corners),
        slab.p2[0],
    )
    ledger = GateMargins.model_construct(
        source_name=name,
        domain=domain,
        x=values[0],
        p=values[1],
        t=values[2],
        g=values[3],
        h_gamma=values[4],
        p2=values[5],
        digest=_fractions_digest(values),
    )
    if ledger.digest != _expected_digests(name, domain)[2]:
        raise ValueError("the frozen exact B69 margins changed")
    return ledger


@cache
def _mixed_slab(name: ChartName, domain: Interval) -> MixedSlab:
    return MixedSlab.model_construct(
        source_name=name,
        domain=domain,
        center_high=_center_high(domain[1]),
        stretching_transfer=_mixed_transfer(domain[1]),
        enclosure=_diagnostic_slab(name, domain),
        vertices=_vertex_values(name, domain),
        margins=_margin_values(name, domain),
    )


def _accepted_slab(slab: MixedSlab) -> bool:
    return all(
        value > 0
        for value in (
            slab.enclosure.primitives[1][0],
            slab.enclosure.primitives[2][0],
            slab.enclosure.primitives[3][0],
            slab.enclosure.signal[0],
            slab.vertices.minimum,
            slab.enclosure.p2[0],
        )
    )


@cache
def _adaptive_chart(name: ChartName) -> AdaptiveChart:
    return AdaptiveChart.model_construct(
        source_name=name,
        cutoff=b59._source_chart(name).cutoff,
        slabs=(_mixed_slab(name, EXTENSION_WINDOW),),
        endpoint=_mixed_slab(name, ENDPOINT_DOMAIN),
    )


@cache
def _bootstrap_probe(horizon: PositiveRational) -> BootstrapProbe:
    source = diagnostics._tail_certificate()
    mixing_cap = 2 * sum(
        (moment * horizon**degree for degree, moment in enumerate(source.wiener[3])),
        start=Fraction(),
    )
    forcing = sum(
        (
            moment * horizon ** (degree + 1) / (degree + 1)
            for degree, moment in enumerate(source.residual_moments, start=4)
        ),
        start=Fraction(),
    )
    denominator = 1 - (mixing_cap + Fraction(1, 4)) * horizon
    if denominator <= 0:
        raise ValueError("the raw B69 finite-center denominator did not close")
    normalized_tail = forcing / denominator
    ledger = BootstrapProbe.model_construct(
        horizon=horizon,
        threshold=source.bootstrap_threshold,
        mixing_cap=mixing_cap,
        forcing=forcing,
        denominator=denominator,
        normalized_tail=normalized_tail,
        normalized_tail_digest=_fraction_digest(normalized_tail),
        denominator_digest=_fraction_digest(denominator),
    )
    expected = {
        EXTENSION_WINDOW[1]: (
            EXPECTED_ACCEPTED_TAIL_DIGEST,
            EXPECTED_ACCEPTED_DENOMINATOR_DIGEST,
        ),
        FIRST_REJECTED_HORIZON: (
            EXPECTED_REJECTED_TAIL_DIGEST,
            EXPECTED_REJECTED_DENOMINATOR_DIGEST,
        ),
    }.get(horizon)
    if (
        expected is not None
        and (
            ledger.normalized_tail_digest,
            ledger.denominator_digest,
        )
        != expected
    ):
        raise ValueError("the frozen B69 bootstrap-probe fingerprints changed")
    return ledger


@cache
def _truth_boundary_values() -> BootstrapTruthBoundary:
    source = diagnostics._tail_certificate()
    accepted = _bootstrap_probe(EXTENSION_WINDOW[1])
    rejected = _bootstrap_probe(FIRST_REJECTED_HORIZON)
    if _fraction_digest(source.bootstrap_threshold) != EXPECTED_THRESHOLD_DIGEST:
        raise ValueError("the frozen B57 bootstrap threshold changed")
    if not (
        accepted.normalized_tail < source.bootstrap_threshold <= rejected.normalized_tail
        and accepted.denominator > 0
        and rejected.denominator > 0
    ):
        raise ValueError("the first B69 bootstrap-grid rejection changed")
    return BootstrapTruthBoundary.model_construct(
        grid_step=BOOTSTRAP_GRID_STEP,
        adjacent_domain=FIRST_REJECTED_DOMAIN,
        accepted_endpoint=accepted,
        first_rejected_grid_probe=rejected,
        threshold_digest=EXPECTED_THRESHOLD_DIGEST,
        accepted_below_threshold=True,
        first_probe_reaches_threshold=True,
        denominators_positive=True,
        primitive_boxes_assessed=False,
        all_sign_gates_assessed=False,
        h_gamma_assessed=False,
        opposite_sign_claimed=False,
        continuum_optimality_claimed=False,
    )


@cache
def _certificate() -> MixedHilbertTwoCutoffCertificate:
    source = _source_b68_certificate()
    return MixedHilbertTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        lemma=MixedHilbertLemmaLedger.model_validate(_mixed_lemma_values().model_dump()),
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=cast(
            tuple[AdaptiveChart, AdaptiveChart],
            tuple(_adaptive_chart(name) for name in CHART_NAMES),
        ),
        truth_boundary=BootstrapTruthBoundary.model_validate(_truth_boundary_values().model_dump()),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b68_source_bytes_and_exact_mixed_lemma_are_local() -> None:
    files = _source_file_lock_values()
    lemma = MixedHilbertLemmaLedger.model_validate(_mixed_lemma_values().model_dump())

    assert files.b68_proof_digest == SOURCE_B68_PROOF_DIGEST
    assert files.b68_test_digest == SOURCE_B68_TEST_DIGEST
    assert lemma.multiplier_constant == 1
    assert lemma.center_two_tail_factor == Fraction(1, 2)
    assert lemma.center_high_factor == Fraction(1, 6)
    assert lemma.retained_ordered_triples == 90
    assert lemma.full_ordered_triples == 125


def test_mixed_multiplier_center_high_and_transfer_identities_are_exact() -> None:
    samples = tuple(Fraction(value, 4) for value in range(9))
    for a in samples:
        for b in samples:
            for r in samples:
                if abs(a - b) <= r <= a + b:
                    numerator = a * abs(r**2 - b**2) + b * abs(r**2 - a**2) + r * abs(a**2 - b**2)
                    assert numerator / ((1 + r**2) * (1 + b**2)) <= (1 + a) ** 2

    high = CenterHighLedger.model_validate(_center_high(EXTENSION_WINDOW[1]).model_dump())
    transfer = MixedTransferLedger.model_validate(_mixed_transfer(EXTENSION_WINDOW[1]).model_dump())
    source = diagnostics._tail_certificate()
    assert high.total_stretching_high < high.previous_stretching_high
    assert sum(high.degree_terms, start=Fraction()) * source.common_dilation**6 / 6 == (
        high.total_stretching_high
    )
    assert transfer.total_stretching_transfer < transfer.b68_stretching_transfer
    assert transfer.total_stretching_transfer == sum(
        (
            *transfer.linear_terms,
            transfer.one_tail,
            transfer.center_two_tail,
            transfer.pure_three_tail,
        ),
        start=Fraction(),
    )
    assert transfer.b68_stretching_transfer - transfer.total_stretching_transfer == (
        source.common_dilation**6
        * (3 * source.lattice_constant - Fraction(1, 2))
        * transfer.center_radius
        * transfer.normalized_tail**2
    )


def test_first_rejected_grid_probe_is_bootstrap_only_and_fail_closed() -> None:
    boundary = BootstrapTruthBoundary.model_validate(_truth_boundary_values().model_dump())

    assert boundary.accepted_endpoint.normalized_tail < boundary.accepted_endpoint.threshold
    assert (
        boundary.first_rejected_grid_probe.normalized_tail
        >= boundary.first_rejected_grid_probe.threshold
    )
    assert boundary.accepted_endpoint.denominator > 0
    assert boundary.first_rejected_grid_probe.denominator > 0
    assert b59._dynamic_tail(EXTENSION_WINDOW[1]).normalized_tail == (
        boundary.accepted_endpoint.normalized_tail
    )
    with pytest.raises(ValueError, match="bootstrap did not close"):
        b59._dynamic_tail(FIRST_REJECTED_HORIZON)
    assert boundary.primitive_boxes_assessed is False
    assert boundary.all_sign_gates_assessed is False
    assert boundary.h_gamma_assessed is False
    assert boundary.opposite_sign_claimed is False
    assert boundary.continuum_optimality_claimed is False


def test_source_local_one_slab_and_endpoint_have_all_two_cutoff_gates() -> None:
    charts = tuple(_adaptive_chart(name) for name in CHART_NAMES)

    for chart in charts:
        assert chart.slabs[0].domain == EXTENSION_WINDOW
        assert chart.endpoint.domain == ENDPOINT_DOMAIN
        for accepted in (*chart.slabs, chart.endpoint):
            assert _accepted_slab(accepted)
            assert accepted.vertices.minimizing_index == 1
            assert (
                accepted.margins.digest == _expected_digests(chart.source_name, accepted.domain)[2]
            )
            previous_high = b59._high_remainders(accepted.domain[1])
            previous_transfer = b68._transfer_errors(chart.source_name, accepted.domain[1])
            assert accepted.enclosure.high_remainders[:3] == previous_high[:3]
            assert accepted.enclosure.high_remainders[4] == previous_high[4]
            assert accepted.enclosure.high_remainders[3] == (
                accepted.center_high.total_stretching_high
            )
            assert accepted.enclosure.transfer_errors[:3] == previous_transfer[:3]
            assert accepted.enclosure.transfer_errors[4] == previous_transfer[4]
            assert accepted.enclosure.transfer_errors[3] == (
                accepted.stretching_transfer.total_stretching_transfer
            )


def test_local_math_vertex_and_bootstrap_forgeries_fail_closed() -> None:
    lemma_forgery = _mixed_lemma_values().model_dump()
    lemma_forgery["center_two_tail_factor"] = Fraction(1)
    with pytest.raises(ValidationError, match="mixed Wiener-adapted lemma"):
        MixedHilbertLemmaLedger.model_validate(lemma_forgery)

    center_high = _center_high(EXTENSION_WINDOW[1])
    high_forgery = center_high.model_dump()
    high_forgery["total_stretching_high"] = center_high.total_stretching_high + 1
    with pytest.raises(ValidationError, match="center bound"):
        CenterHighLedger.model_validate(high_forgery)

    mixed_transfer = _mixed_transfer(EXTENSION_WINDOW[1])
    transfer_forgery = mixed_transfer.model_dump()
    transfer_forgery["center_two_tail"] = mixed_transfer.center_two_tail + 1
    with pytest.raises(ValidationError, match="mixed Hilbert tail transfer"):
        MixedTransferLedger.model_validate(transfer_forgery)

    mixed_slab = _mixed_slab("high", EXTENSION_WINDOW)
    slab_forgery = mixed_slab.model_dump()
    slab_forgery["vertices"]["minimum"] = mixed_slab.vertices.minimum + 1
    with pytest.raises(ValidationError, match="vertex minimum"):
        MixedSlab.model_validate(slab_forgery)

    boundary_forgery = _truth_boundary_values().model_dump()
    boundary_forgery["primitive_boxes_assessed"] = True
    with pytest.raises(ValidationError):
        BootstrapTruthBoundary.model_validate(boundary_forgery)


def test_full_sealed_b68_transitive_certificate_schedule_and_scope() -> None:
    certificate = _certificate()

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert certificate.previous_window == _source_b68_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert certificate.extension_slabs == (certificate.extension_window,)
    assert certificate.common_window == COMMON_WINDOW
    assert certificate.charts == tuple(_adaptive_chart(name) for name in CHART_NAMES)
    assert all(
        _accepted_slab(accepted)
        for chart in certificate.charts
        for accepted in (*chart.slabs, chart.endpoint)
    )

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b68_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes or transitive certificate"):
        MixedHilbertTwoCutoffCertificate.model_validate(source_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = (
        (certificate.extension_window[0], certificate.extension_window[1] - BOOTSTRAP_GRID_STEP),
    )
    with pytest.raises(ValidationError, match="schedule or theorem boundary"):
        MixedHilbertTwoCutoffCertificate.model_validate(schedule_forgery)

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="nonclaims"):
        MixedHilbertTwoCutoffCertificate.model_validate(scope_forgery)


def test_proof_records_mixed_bound_density_schedule_and_truth_boundary() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "N/[(1+r^2)(1+b^2)] <= (1+a)^2",
        "fixed-`p` shift is an `l2` isometry",
        "density of finite Fourier fields",
        "the sole factor `1/2`",
        "the sole factor `1/6`",
        "90 ordered triples",
        "C_lat remains only on the pure three-tail term",
        "[3.637481262365085e-6,5.967410282212458e-6]",
        "`X`, `P`, `T`, `G`, `H_gamma`, and `P2`",
        "first rejected point on the frozen `1e-21` bootstrap grid",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase
