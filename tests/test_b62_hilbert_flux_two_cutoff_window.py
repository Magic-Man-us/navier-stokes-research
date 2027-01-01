from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b60_hilbert_stretching_transfer_window as b60
import test_b61_adaptive_hilbert_two_cutoff_window as b61
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as low_projection
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type ExactField = exact.ExactField
type Mode = exact.Mode
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ChartName = Literal["high", "low"]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B61_PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b61-adaptive-hilbert-two-cutoff-window.md"
SOURCE_B61_TEST_PATH = REPOSITORY_ROOT / "tests" / "test_b61_adaptive_hilbert_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b62-hilbert-flux-two-cutoff-window.md"
SOURCE_B61_PROOF_DIGEST = "b8adf55ed02008bcf716f7cbae4cf918e1e5503542790a2fb2a73990caeada43"
SOURCE_B61_TEST_DIGEST = "e6f384181e4173b086f08483107176494e4463977fa3b83835824a35dabf90e0"
EXPECTED_DIRECTION_COUNT = 1_852
EXPECTED_OUTSIDE_MODE = (1, 2, 4)
EXPECTED_GRADIENT_SUPPORT = (204, 224)
EXPECTED_GRADIENT_DIGEST = (
    "e9aca3b4d8f82efdf8b6fe656c4ca469192cca7c05b3de1c19a019077b917df4",
    "cc83c93d4f5d9fe27f3b3011c38834301cdc2a1bdb62338f57eda91ad4040f49",
)
EXPECTED_K_F_SQUARED = (
    Fraction(
        5871200129370040043106017410729480876984405583108841935309258333944880376419119063404914445290521899315642567967635205339325981779068805375917143389256551679528413822874609890356015657853499167896821776306223782816337135596416729377342820065479444964814435673570515962860389769683497991870381038653406350664,
        8310048584684104240394654366603198387334549471295169975485120175827529022123673018823385286868584584861774474295477587641914350089815490877499316748675036598673768250762996799530620591772109374059360681190076034809616118323064655809312491130291926125541012363205797270614042420919726947014892515,
    ),
    Fraction(
        1178368395343540641391435153384388559117510887354153657480708252376883178669416253531636802332869745494315096788454057855797527018593328207262729638373644023966790200238233754869273550972542395952117749560044964311502318893844846052408659104732419015352786530705387252444836969954111134785264075590031179807156,
        42409929004645157146642159213047382556850712050866131446894234586937409344593541036273842710718967015249789936579306070246553140069909201233862909930074230307680345580930370766524072543984850240902113173589877841142083203507837681226819281525052958482712586648084808099519465514696370071697806625,
    ),
)
EXPECTED_K_F_UPPER = (840_547, 5_271_167)
PICOSECOND = Fraction(1, 1_000_000_000_000)
NANOSECOND = Fraction(1, 1_000_000_000)
EXTENSION_SLABS: tuple[Interval, ...] = (
    (331_000 * PICOSECOND, 473_734 * PICOSECOND),
    (473_734 * PICOSECOND, 518_403 * PICOSECOND),
    (518_403 * PICOSECOND, 526_209 * PICOSECOND),
    (526_209 * PICOSECOND, 527_515 * PICOSECOND),
    (527_515 * PICOSECOND, 527_732 * PICOSECOND),
    (527_732 * PICOSECOND, 527_768 * PICOSECOND),
    (527_768 * PICOSECOND, 527_774 * PICOSECOND),
    (527_774 * PICOSECOND, 527_775 * PICOSECOND),
)
EXTENSION_WINDOW = (331 * NANOSECOND, 527_775 * PICOSECOND)
COMMON_WINDOW = (2 * NANOSECOND, 527_775 * PICOSECOND)
REJECTED_EXTENSION = (527_775 * PICOSECOND, 527_776 * PICOSECOND)
TRANSFER_COMPARISON_TIME = 400 * NANOSECOND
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

    b61_proof_digest: Digest
    b61_test_digest: Digest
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
            raise ValueError("the sealed B57/B58/B59/B60/B61 source bytes changed")
        return self


class _GradientValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    c0_digest: Digest
    direction_count: PositiveInteger
    support_count: PositiveInteger
    gradient_digest: Digest
    k_f_squared: PositiveRational
    k_f_upper: PositiveInteger
    equality_shell_count: NonnegativeInteger
    outside_mode: Mode
    outside_action: Rational


class FluxGradientLedger(_GradientValues):
    @model_validator(mode="after")
    def reconstructs_flux_gradient(self) -> Self:
        if self.model_dump() != _gradient_values(self.source_name).model_dump():
            raise ValueError("the exact cutoff-flux gradient ledger must be reconstructed")
        return self


class FluxTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    horizon: PositiveRational
    a0: PositiveRational
    z: PositiveRational
    y: PositiveRational
    expansion_remainder: PositiveRational
    linear_flux_transfer: PositiveRational
    nonlinear_flux_transfer: PositiveRational
    total_flux_transfer: PositiveRational
    generic_flux_transfer: PositiveRational

    @model_validator(mode="after")
    def reconstructs_flux_transfer(self) -> Self:
        if self != _flux_transfer(self.source_name, self.horizon):
            raise ValueError("the cutoff-specific Hilbert flux transfer must be reconstructed")
        return self


class AdaptiveSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    flux_transfer: FluxTransferLedger
    enclosure: diagnostics.DiagnosticSlab

    @model_validator(mode="after")
    def reconstructs_local_slab(self) -> Self:
        if not (Fraction() < self.domain[0] < self.domain[1]):
            raise ValueError("the adaptive Hilbert flux slab must be positive and ordered")
        if self.flux_transfer.horizon != self.domain[1]:
            raise ValueError("each adaptive Hilbert flux slab must use its right endpoint")
        if self != _adaptive_slab(self.source_name, self.domain):
            raise ValueError("the adaptive Hilbert flux slab must be independently reconstructed")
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
            raise ValueError("the adaptive Hilbert flux chart cutoff changed")
        if tuple(slab.domain for slab in self.slabs) != EXTENSION_SLABS:
            raise ValueError("the exact adaptive Hilbert flux slab schedule changed")
        expected = tuple(_adaptive_slab(self.source_name, domain) for domain in EXTENSION_SLABS)
        if self.slabs != expected:
            raise ValueError("every adaptive Hilbert flux chart slab must be reconstructed")
        if not all(_slab_is_positive(slab.enclosure) for slab in self.slabs):
            raise ValueError("an accepted adaptive Hilbert flux slab lost a required sign")
        return self


class _CertificateValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    gradients: tuple[FluxGradientLedger, FluxGradientLedger]
    comparison_transfers: tuple[FluxTransferLedger, FluxTransferLedger]
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_slabs: tuple[AdaptiveSlab, AdaptiveSlab]


class HilbertFluxTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    gradients: tuple[FluxGradientLedger, FluxGradientLedger]
    comparison_time: PositiveRational
    comparison_transfers: tuple[FluxTransferLedger, FluxTransferLedger]
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_domain: Interval
    rejected_slabs: tuple[AdaptiveSlab, AdaptiveSlab]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_hilbert_flux_window(self) -> Self:
        source = _source_b61_certificate()
        expected = _certificate_values()
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the Hilbert flux theorem source locks changed")
        if (
            self.comparison_time,
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
            self.rejected_domain,
        ) != (
            TRANSFER_COMPARISON_TIME,
            source.common_window,
            EXTENSION_SLABS,
            EXTENSION_WINDOW,
            COMMON_WINDOW,
            REJECTED_EXTENSION,
        ):
            raise ValueError("the Hilbert flux comparison, schedule, or boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the adaptive Hilbert flux extension slabs must be contiguous")
        if (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1]) != EXTENSION_WINDOW:
            raise ValueError("the adaptive Hilbert flux slab union changed")
        if self.previous_window[1] != self.extension_window[0]:
            raise ValueError("the B61/B62 join must be gap-free")
        if (
            self.gradients,
            self.comparison_transfers,
            self.charts,
            self.rejected_slabs,
        ) != (
            expected.gradients,
            expected.comparison_transfers,
            expected.charts,
            expected.rejected_slabs,
        ):
            raise ValueError("the Hilbert flux two-cutoff certificate changed")
        if tuple(gradient.source_name for gradient in self.gradients) != ("high", "low"):
            raise ValueError("the high and low flux gradients changed order")
        if tuple(chart.source_name for chart in self.charts) != ("high", "low"):
            raise ValueError("the accepted high and low flux charts changed order")
        if tuple(slab.source_name for slab in self.rejected_slabs) != ("high", "low"):
            raise ValueError("the rejected high and low flux slabs changed order")
        if not all(_rejection_has_only_t_failure(slab.enclosure) for slab in self.rejected_slabs):
            raise ValueError("the rejected slabs changed their exact T-only boundary")
        if not _comparison_is_rigorously_sharper(self.comparison_transfers):
            raise ValueError("the exact four-hundred-nanosecond flux comparison changed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the Hilbert flux theorem boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _chart_index(name: ChartName) -> int:
    return 0 if name == "high" else 1


@cache
def _source_lock_values() -> _SourceLockValues:
    b61_proof_digest = _sha256(SOURCE_B61_PROOF_PATH)
    b61_test_digest = _sha256(SOURCE_B61_TEST_PATH)
    if (b61_proof_digest, b61_test_digest) != (
        SOURCE_B61_PROOF_DIGEST,
        SOURCE_B61_TEST_DIGEST,
    ):
        raise ValueError("the sealed B61 source bytes changed")
    source = b61._certificate()
    return _SourceLockValues(
        b61_proof_digest=b61_proof_digest,
        b61_test_digest=b61_test_digest,
        b60_proof_digest=source.source_locks.b60_proof_digest,
        b60_test_digest=source.source_locks.b60_test_digest,
        b59_proof_digest=source.source_locks.b59_proof_digest,
        b59_test_digest=source.source_locks.b59_test_digest,
        b57_diagnostics_digest=source.source_locks.b57_diagnostics_digest,
        b58_proof_digest=source.source_locks.b58_proof_digest,
        b58_test_digest=source.source_locks.b58_test_digest,
    )


@cache
def _source_b61_certificate() -> b61.AdaptiveHilbertTwoCutoffCertificate:
    _source_lock_values()
    return b61._certificate()


def _sharp_low(field: ExactField, cutoff: PositiveInteger) -> ExactField:
    return low_projection._sharp_low(field, cutoff)


def _flux(field: ExactField, cutoff: PositiveInteger) -> Rational:
    return jet._l2_inner(
        _sharp_low(field, cutoff),
        _sharp_low(exact._nonlinear(field), cutoff),
    )


def _flux_derivative(
    field: ExactField,
    direction: ExactField,
    cutoff: PositiveInteger,
) -> Rational:
    low_field = _sharp_low(field, cutoff)
    low_direction = _sharp_low(direction, cutoff)
    low_nonlinear = _sharp_low(exact._nonlinear(field), cutoff)
    low_linearized = _sharp_low(exact._linearized_nonlinear(field, direction), cutoff)
    return jet._l2_inner(low_direction, low_nonlinear) + jet._l2_inner(
        low_field,
        low_linearized,
    )


@cache
def _center_low_values(cutoff: PositiveInteger) -> tuple[ExactField, ExactField]:
    c0 = b60._normalized_c0()
    return _sharp_low(c0, cutoff), _sharp_low(exact._nonlinear(c0), cutoff)


def _center_flux_derivative(direction: ExactField, cutoff: PositiveInteger) -> Rational:
    c0 = b60._normalized_c0()
    low_center, low_nonlinear = _center_low_values(cutoff)
    low_linearized = _sharp_low(exact._linearized_nonlinear(c0, direction), cutoff)
    return jet._l2_inner(_sharp_low(direction, cutoff), low_nonlinear) + jet._l2_inner(
        low_center,
        low_linearized,
    )


@cache
def _gradient_fields() -> tuple[ExactField, ExactField]:
    _source_b61_certificate()
    c0 = b60._normalized_c0()
    nonlinear = exact._nonlinear(c0)
    names: tuple[ChartName, ChartName] = ("high", "low")
    cutoffs = tuple(b59._source_chart(name).cutoff for name in names)
    low_centers = tuple(_sharp_low(c0, cutoff) for cutoff in cutoffs)
    gradients: list[ExactField] = [{}, {}]
    for direction in moving._complete_directions(c0):
        linearized = exact._linearized_nonlinear(c0, direction)
        denominator = jet._l2_inner(direction, direction)
        for index, cutoff in enumerate(cutoffs):
            action = jet._l2_inner(_sharp_low(direction, cutoff), nonlinear) + jet._l2_inner(
                low_centers[index],
                linearized,
            )
            gradients[index] = moving._add(
                gradients[index],
                tail_generator._scale(direction, action / denominator),
            )
    return gradients[0], gradients[1]


def _weighted_flux_gradient(gradient: ExactField) -> ExactField:
    dilation = tail_generator.COMMON_DILATION
    return {
        mode: exact._vector_scale(
            value,
            (Fraction(dilation**2, dilation**2 + exact._mode_squared(mode)), Fraction()),
        )
        for mode, value in gradient.items()
    }


def _outside_direction() -> ExactField:
    basis = exact._integer_transverse_basis(EXPECTED_OUTSIDE_MODE)[0]
    return exact._direction_field(EXPECTED_OUTSIDE_MODE, basis, exact.ONE_GAUSSIAN)


@cache
def _gradient_values(name: ChartName) -> _GradientValues:
    c0 = b60._normalized_c0()
    source = b59._source_chart(name)
    directions = moving._complete_directions(c0)
    gradient = _gradient_fields()[_chart_index(name)]
    weighted = _weighted_flux_gradient(gradient)
    k_f_squared = jet._l2_inner(weighted, weighted)
    expected_index = _chart_index(name)
    complete_modes = set(moving._complete_modes(c0))
    allowed_modes = complete_modes | {exact._negate_mode(mode) for mode in complete_modes}
    if len(directions) != EXPECTED_DIRECTION_COUNT:
        raise ValueError("the complete cutoff-flux tangent basis changed")
    if not set(gradient) <= allowed_modes:
        raise ValueError("the cutoff-flux gradient escaped its complete interaction support")
    if any(
        _center_flux_derivative(direction, source.cutoff) != jet._l2_inner(gradient, direction)
        for direction in directions
    ):
        raise ValueError("the exact cutoff-flux derivative representation changed")
    outside = _outside_direction()
    outside_action = _center_flux_derivative(outside, source.cutoff)
    if EXPECTED_OUTSIDE_MODE in allowed_modes or exact._negate_mode(EXPECTED_OUTSIDE_MODE) in (
        allowed_modes
    ):
        raise ValueError("the cutoff-flux outside-support witness entered the complete support")
    if outside_action != 0 or jet._l2_inner(gradient, outside) != 0:
        raise ValueError("the cutoff-flux outside-support witness stopped vanishing")
    support_count = len(gradient)
    gradient_digest = tail_generator._field_digest(gradient)
    equality_shell_count = sum(
        1 for mode in gradient if exact._mode_squared(mode) == source.cutoff**2
    )
    k_f_upper = EXPECTED_K_F_UPPER[expected_index]
    if (
        support_count,
        gradient_digest,
        k_f_squared,
        equality_shell_count,
    ) != (
        EXPECTED_GRADIENT_SUPPORT[expected_index],
        EXPECTED_GRADIENT_DIGEST[expected_index],
        EXPECTED_K_F_SQUARED[expected_index],
        0,
    ):
        raise ValueError("the frozen exact cutoff-flux gradient constants changed")
    if not ((k_f_upper - 1) ** 2 < k_f_squared <= k_f_upper**2):
        raise ValueError("the integer cutoff-flux Hilbert ceiling is not strict")
    return _GradientValues(
        source_name=name,
        cutoff=source.cutoff,
        c0_digest=tail_generator._field_digest(c0),
        direction_count=len(directions),
        support_count=support_count,
        gradient_digest=gradient_digest,
        k_f_squared=k_f_squared,
        k_f_upper=k_f_upper,
        equality_shell_count=equality_shell_count,
        outside_mode=EXPECTED_OUTSIDE_MODE,
        outside_action=outside_action,
    )


@cache
def _flux_transfer(name: ChartName, horizon: PositiveRational) -> FluxTransferLedger:
    _source_b61_certificate()
    source_tail = diagnostics._tail_certificate()
    dynamic_tail = b59._dynamic_tail(horizon)
    source = b59._source_chart(name)
    dilation = source_tail.common_dilation
    a0 = source_tail.wiener[2][0]
    z = sum(
        (source_tail.wiener[2][degree] * horizon**degree for degree in range(1, 5)),
        start=Fraction(),
    )
    y = dynamic_tail.normalized_tail
    expansion_remainder = 6 * a0 * z * y + 3 * z**2 * y + 3 * (a0 + z) * y**2 + y**3
    linear_transfer = dilation**3 * _gradient_values(name).k_f_upper * y
    nonlinear_transfer = dilation**4 * source_tail.lattice_constant * expansion_remainder
    return FluxTransferLedger.model_construct(
        source_name=name,
        cutoff=source.cutoff,
        horizon=horizon,
        a0=a0,
        z=z,
        y=y,
        expansion_remainder=expansion_remainder,
        linear_flux_transfer=linear_transfer,
        nonlinear_flux_transfer=nonlinear_transfer,
        total_flux_transfer=linear_transfer + nonlinear_transfer,
        generic_flux_transfer=b59._transfer_errors(horizon)[4],
    )


def _transfer_errors(name: ChartName, time: PositiveRational) -> ErrorQuintet:
    generic = b59._transfer_errors(time)
    targeted_t = b61._targeted_transfer(time).total_stretching_transfer
    targeted_f = _flux_transfer(name, time).total_flux_transfer
    return generic[0], generic[1], generic[2], targeted_t, targeted_f


def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    physical_series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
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
        transfer_errors=_transfer_errors(name, domain[1]),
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


def _rejection_has_only_t_failure(slab: diagnostics.DiagnosticSlab) -> bool:
    return all(
        (
            slab.primitives[1][0] > 0,
            slab.primitives[2][0] > 0,
            slab.primitives[3][0] <= 0 < slab.primitives[3][1],
            slab.signal[0] > 0,
            slab.gamma[0] > 0,
            slab.p2[0] > 0,
        )
    )


def _comparison_is_rigorously_sharper(
    transfers: tuple[FluxTransferLedger, FluxTransferLedger],
) -> bool:
    high, low = transfers
    return all(
        (
            high.horizon == low.horizon == TRANSFER_COMPARISON_TIME,
            high.total_flux_transfer < low.total_flux_transfer,
            10_000 * high.total_flux_transfer < high.generic_flux_transfer,
            high.generic_flux_transfer < 11_000 * high.total_flux_transfer,
            10_000 * low.total_flux_transfer < low.generic_flux_transfer,
            low.generic_flux_transfer < 11_000 * low.total_flux_transfer,
        )
    )


def _adaptive_slab(name: ChartName, domain: Interval) -> AdaptiveSlab:
    return AdaptiveSlab.model_construct(
        source_name=name,
        domain=domain,
        flux_transfer=_flux_transfer(name, domain[1]),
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
        gradients=(
            FluxGradientLedger.model_validate(_gradient_values("high").model_dump()),
            FluxGradientLedger.model_validate(_gradient_values("low").model_dump()),
        ),
        comparison_transfers=(
            FluxTransferLedger.model_validate(
                _flux_transfer("high", TRANSFER_COMPARISON_TIME).model_dump()
            ),
            FluxTransferLedger.model_validate(
                _flux_transfer("low", TRANSFER_COMPARISON_TIME).model_dump()
            ),
        ),
        charts=(_adaptive_chart("high"), _adaptive_chart("low")),
        rejected_slabs=(
            _adaptive_slab("high", REJECTED_EXTENSION),
            _adaptive_slab("low", REJECTED_EXTENSION),
        ),
    )


@cache
def _certificate() -> HilbertFluxTwoCutoffCertificate:
    source = _source_b61_certificate()
    values = _certificate_values()
    return HilbertFluxTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        gradients=values.gradients,
        comparison_time=TRANSFER_COMPARISON_TIME,
        comparison_transfers=values.comparison_transfers,
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=values.charts,
        rejected_domain=REJECTED_EXTENSION,
        rejected_slabs=values.rejected_slabs,
        nonclaims=NONCLAIMS,
    )


def test_source_lock_sharp_cutoff_and_gap_free_schedule() -> None:
    certificate = _certificate()

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert certificate.previous_window == _source_b61_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert all(left[1] == right[0] for left, right in pairwise(EXTENSION_SLABS))
    assert certificate.common_window == COMMON_WINDOW
    for gradient in certificate.gradients:
        equality = exact._direction_field(
            (gradient.cutoff, 0, 0),
            exact._integer_transverse_basis((gradient.cutoff, 0, 0))[0],
            exact.ONE_GAUSSIAN,
        )
        exterior = exact._direction_field(
            (gradient.cutoff, 1, 0),
            exact._integer_transverse_basis((gradient.cutoff, 1, 0))[0],
            exact.ONE_GAUSSIAN,
        )
        combined = moving._add(equality, exterior)
        assert _sharp_low(combined, gradient.cutoff) == equality


def test_exact_flux_gradients_represent_every_direction_and_outside_witness() -> None:
    certificate = _certificate()
    c0 = b60._normalized_c0()
    directions = moving._complete_directions(c0)
    outside = _outside_direction()

    for index, ledger in enumerate(certificate.gradients):
        gradient = _gradient_fields()[index]
        assert ledger.support_count == EXPECTED_GRADIENT_SUPPORT[index]
        assert ledger.gradient_digest == EXPECTED_GRADIENT_DIGEST[index]
        assert ledger.k_f_squared == EXPECTED_K_F_SQUARED[index]
        assert (ledger.k_f_upper - 1) ** 2 < ledger.k_f_squared <= ledger.k_f_upper**2
        assert ledger.equality_shell_count == 0
        assert all(
            _center_flux_derivative(direction, ledger.cutoff) == jet._l2_inner(gradient, direction)
            for direction in directions
        )
        assert _center_flux_derivative(outside, ledger.cutoff) == 0
        assert jet._l2_inner(gradient, outside) == 0
        nonzero_direction = next(
            direction
            for direction in directions
            if _center_flux_derivative(direction, ledger.cutoff) != 0
        )
        assert _center_flux_derivative(nonzero_direction, ledger.cutoff) == _flux_derivative(
            c0,
            nonzero_direction,
            ledger.cutoff,
        )
        plus = moving._add(c0, nonzero_direction)
        minus = moving._add(c0, tail_generator._scale(nonzero_direction, Fraction(-1)))
        assert _flux(plus, ledger.cutoff) - _flux(minus, ledger.cutoff) == (
            2 * _center_flux_derivative(nonzero_direction, ledger.cutoff)
            + 2 * _flux(nonzero_direction, ledger.cutoff)
        )


def test_cutoff_specific_flux_transfers_are_exact_and_sharper_at_four_hundred_ns() -> None:
    certificate = _certificate()

    assert _comparison_is_rigorously_sharper(certificate.comparison_transfers)
    for chart in certificate.charts:
        for slab in chart.slabs:
            generic = b59._transfer_errors(slab.domain[1])
            targeted = slab.enclosure.transfer_errors
            assert targeted[:3] == generic[:3]
            assert targeted[3] == b61._targeted_transfer(slab.domain[1]).total_stretching_transfer
            assert targeted[4] == slab.flux_transfer.total_flux_transfer
            assert targeted[3] < generic[3]
            assert targeted[4] < generic[4]


def test_every_accepted_slab_closes_both_cutoff_charts() -> None:
    certificate = _certificate()

    for chart in certificate.charts:
        for slab in chart.slabs:
            assert slab.flux_transfer.horizon == slab.domain[1]
            assert slab.enclosure == _diagnostic_slab(chart.source_name, slab.domain)
            assert _slab_is_positive(slab.enclosure)


def test_rejected_extension_has_only_t_lower_enclosure_failure() -> None:
    certificate = _certificate()

    for slab in certificate.rejected_slabs:
        assert slab.domain == REJECTED_EXTENSION
        assert _rejection_has_only_t_failure(slab.enclosure)
    assert "the rejected extension is enclosure insufficiency, not an opposite-sign theorem" in (
        certificate.nonclaims
    )


def test_synchronized_source_gradient_transfer_slab_rejection_and_scope_forgeries_fail() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b61_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        HilbertFluxTwoCutoffCertificate.model_validate(source_forgery)

    gradient_forgery = certificate.gradients[0].model_dump()
    gradient_forgery["k_f_squared"] = certificate.gradients[0].k_f_squared + Fraction(1)
    with pytest.raises(ValidationError, match="gradient ledger"):
        FluxGradientLedger.model_validate(gradient_forgery)

    transfer_forgery = certificate.comparison_transfers[0].model_dump()
    transfer_forgery["linear_flux_transfer"] = certificate.comparison_transfers[
        0
    ].linear_flux_transfer + Fraction(1)
    transfer_forgery["total_flux_transfer"] = certificate.comparison_transfers[
        0
    ].total_flux_transfer + Fraction(1)
    with pytest.raises(ValidationError, match="flux transfer"):
        FluxTransferLedger.model_validate(transfer_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = (
        *certificate.extension_slabs[:-1],
        (certificate.extension_slabs[-1][0], 527_776 * PICOSECOND),
    )
    schedule_forgery["extension_window"] = (
        certificate.extension_window[0],
        527_776 * PICOSECOND,
    )
    schedule_forgery["common_window"] = (certificate.common_window[0], 527_776 * PICOSECOND)
    with pytest.raises(ValidationError, match="schedule, or boundary"):
        HilbertFluxTwoCutoffCertificate.model_validate(schedule_forgery)

    slab_forgery = certificate.model_dump()
    forged_chart = certificate.charts[0].model_dump()
    forged_slab = certificate.charts[0].slabs[-1].model_dump()
    forged_enclosure = certificate.charts[0].slabs[-1].enclosure.model_dump()
    forged_primitives = list(certificate.charts[0].slabs[-1].enclosure.primitives)
    forged_primitives[4] = (
        forged_primitives[4][0] + Fraction(1),
        forged_primitives[4][1] + Fraction(1),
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
        HilbertFluxTwoCutoffCertificate.model_validate(slab_forgery)

    rejected_forgery = certificate.model_dump()
    forged_rejected = certificate.rejected_slabs[0].model_dump()
    forged_rejected_enclosure = certificate.rejected_slabs[0].enclosure.model_dump()
    rejected_primitives = list(certificate.rejected_slabs[0].enclosure.primitives)
    rejected_primitives[3] = (
        rejected_primitives[3][0] - Fraction(1),
        rejected_primitives[3][1] - Fraction(1),
    )
    forged_rejected_enclosure["primitives"] = tuple(rejected_primitives)
    forged_rejected_enclosure["signal"], forged_rejected_enclosure["gamma"] = (
        b59._diagnostic_intervals(cast(PrimitiveIntervals, tuple(rejected_primitives)))
    )
    forged_rejected_enclosure["p2"] = b59._p2_interval(
        cast(PrimitiveIntervals, tuple(rejected_primitives)),
        certificate.rejected_slabs[0].enclosure.cutoff,
    )
    forged_rejected["enclosure"] = forged_rejected_enclosure
    rejected_forgery["rejected_slabs"] = (
        forged_rejected,
        certificate.rejected_slabs[1].model_dump(),
    )
    with pytest.raises(ValidationError, match="independently reconstructed"):
        HilbertFluxTwoCutoffCertificate.model_validate(rejected_forgery)

    nonclaim_forgery = certificate.model_dump()
    nonclaim_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="theorem boundary"):
        HilbertFluxTwoCutoffCertificate.model_validate(nonclaim_forgery)


def test_proof_records_hilbert_flux_result_and_exact_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "full exact rational values",
        "sharp equality convention",
        "outside-support witness",
        "[2e-9,527.775e-9]",
        "both cutoffs",
        "`X`, `P`, `T`, `G`, `H_gamma`, and P2",
        "only `T` loses a positive lower enclosure",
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
