from __future__ import annotations

import hashlib
import logging
import platform
import sys
from decimal import Decimal
from fractions import Fraction
from functools import cache
from pathlib import Path
from time import perf_counter
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.set_int_max_str_digits(0)
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

import b57_two_scale_p4_generator as tail_generator  # noqa: E402
import test_b46_sixth_order_h2_tail_residence as interval  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402
import test_h1_compact_h2_bounded_p1_neighborhood as low_projection  # noqa: E402
import test_moving_normal_residual_sign_obstruction as moving  # noqa: E402

type Rational = Fraction
type ExactField = exact.ExactField
type FieldSeries = tuple[ExactField, ...]
type ScalarSeries = tuple[Rational, ...]
type PrimitiveSeries = tuple[ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries, ScalarSeries]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = tuple[Interval, Interval, Interval, Interval, Interval]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type PositiveInteger = Annotated[int, Field(gt=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type ChartName = Literal["high", "low"]
type SlabName = Literal["left", "right", "bridge"]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ErrorQuintet = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]

SCHEMA_VERSION = "b57-two-scale-p4-diagnostics-v1"
SOURCE_TAIL_DIGEST = "42451755ee0aac6691fc996a9a7869eee251fd57c50e06cf192cdf77aa60139e"
EXPECTED_PRIMITIVE_DIGESTS: tuple[Digest, Digest] = (
    "fade20b94166ed6e68e2db46ed45067f6f4eb06a3cf987422629b4de9f68b8eb",
    "128ddb6180b287f3c95e089b641d315f4245e35398ee645a28f2374c61697637",
)
EXPECTED_PASSAGE_CLOSES = False
EXPECTED_CERTIFICATE_DIGEST = "22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555"
CERTIFICATE_PATH = REPOSITORY_ROOT / "proofs" / "b57-two-scale-p4-diagnostics.json"
SCOUT_FLAG = "--scout"
WRITE_FROM_SCOUT_FLAG = "--write-from-scout"
WRITE_FLAG = "--write"
NONCLAIMS = (
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class DiagnosticSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: SlabName
    cutoff: PositiveInteger
    domain: Interval
    high_remainders: ErrorQuintet
    transfer_errors: ErrorQuintet
    primitives: PrimitiveIntervals
    signal: Interval
    gamma: Interval
    p2: Interval

    @model_validator(mode="after")
    def reconstructs_products_and_orders_intervals(self) -> Self:
        if not (Fraction() <= self.domain[0] <= self.domain[1]):
            raise ValueError("the diagnostic slab domain must be ordered")
        intervals = (*self.primitives, self.signal, self.gamma, self.p2)
        if any(lower > upper for lower, upper in intervals):
            raise ValueError("every diagnostic interval must be ordered")
        if (self.signal, self.gamma, self.p2) != (
            *_diagnostic_intervals(self.primitives),
            _p2_interval(self.primitives, self.cutoff),
        ):
            raise ValueError("the slab products must be reconstructed from primitives")
        return self


class DiagnosticChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: ChartName
    cutoff: PositiveInteger
    window: Interval
    primitive_digest: Digest
    normalized_primitives: PrimitiveSeries
    slabs: tuple[DiagnosticSlab, DiagnosticSlab, DiagnosticSlab]

    @model_validator(mode="after")
    def freezes_chart_identity(self) -> Self:
        expected_cutoff, expected_window = _chart_fingerprint(self.name)
        if (self.cutoff, self.window) != (expected_cutoff, expected_window):
            raise ValueError("the cutoff chart fingerprint changed")
        if self.primitive_digest != _primitive_digest(self.normalized_primitives):
            raise ValueError("the primitive-series digest must be reconstructed")
        if tuple(slab.name for slab in self.slabs) != ("left", "right", "bridge"):
            raise ValueError("the chart slab order changed")
        if any(slab.cutoff != self.cutoff for slab in self.slabs):
            raise ValueError("every slab must use its chart cutoff")
        return self


class RawDiagnosticsLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Annotated[str, Field(pattern=r"^b57-two-scale-p4-diagnostics-v1$")]
    source_tail_digest: Digest
    support_counts: tuple[PositiveInteger, ...]
    field_digests: tuple[Digest, ...]
    worker_count: PositiveInteger
    charts: tuple[DiagnosticChart, DiagnosticChart]
    passage_closes: bool
    nonclaims: tuple[ScopeStatement, ...]


class TwoScaleDiagnosticsCertificate(RawDiagnosticsLedger):
    @model_validator(mode="after")
    def reconstructs_every_diagnostic_interval(self) -> Self:
        tail = _tail_certificate()
        if (
            self.schema_version,
            self.source_tail_digest,
            self.support_counts,
            self.field_digests,
            self.worker_count,
        ) != (
            SCHEMA_VERSION,
            SOURCE_TAIL_DIGEST,
            tail.support_counts,
            tail.field_digests,
            tail.worker_count,
        ):
            raise ValueError("the diagnostic source fingerprint changed")
        if tuple(chart.name for chart in self.charts) != ("high", "low"):
            raise ValueError("the high and low charts changed order")
        if tuple(chart.primitive_digest for chart in self.charts) != EXPECTED_PRIMITIVE_DIGESTS:
            raise ValueError("the exact primitive-series digests changed")
        expected_charts = tuple(
            _chart_from_primitives(chart.name, chart.normalized_primitives, tail)
            for chart in self.charts
        )
        if self.charts != expected_charts:
            raise ValueError("every diagnostic interval must be reconstructed")
        expected_passage = _passage_closes(self.charts)
        if (
            self.passage_closes != expected_passage
            or self.passage_closes is not EXPECTED_PASSAGE_CLOSES
        ):
            raise ValueError("the two-cutoff passage outcome changed")
        if not _positive_windows(self.charts):
            raise ValueError("the two separated positive-orientation windows failed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the diagnostic theorem boundary changed")
        return self


@cache
def _tail_certificate() -> tail_generator.TwoScaleP4Certificate:
    certificate_bytes = tail_generator.CERTIFICATE_PATH.read_bytes()
    if hashlib.sha256(certificate_bytes).hexdigest() != SOURCE_TAIL_DIGEST:
        raise ValueError("the source tail certificate bytes changed")
    return tail_generator.TwoScaleP4Certificate.model_validate_json(certificate_bytes)


def _chart_fingerprint(name: ChartName) -> tuple[PositiveInteger, Interval]:
    if name == "high":
        return tail_generator.HIGH_CUTOFF, tail_generator.FAST_DOMAIN
    return tail_generator.LOW_CUTOFF, tail_generator.SLOW_DOMAIN


def _weighted_inner(left: ExactField, right: ExactField, power: int) -> Rational:
    total = exact.ZERO_GAUSSIAN
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is None:
            continue
        contribution = exact._vector_dot(exact._vector_conjugate(left_value), right_value)
        total = exact._gaussian_add(
            total,
            exact._gaussian_scale(
                contribution,
                Fraction(exact._mode_squared(mode) ** power),
            ),
        )
    return moving._real(total)


def _series_pair(left: FieldSeries, right: FieldSeries, power: int) -> ScalarSeries:
    return tuple(
        sum(
            (
                _weighted_inner(left[left_degree], right[degree - left_degree], power)
                for left_degree in range(len(left))
                if 0 <= degree - left_degree < len(right)
            ),
            start=Fraction(),
        )
        for degree in range(5)
    )


def _subtract_mode(left: exact.Mode, right: exact.Mode) -> exact.Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _q_target_pair(
    target: ExactField,
    left: ExactField,
    right: ExactField,
    *,
    enstrophy: bool,
) -> Rational:
    total = exact.ZERO_GAUSSIAN
    for target_mode, target_value in target.items():
        paired_target = (
            exact._vector_scale(
                target_value,
                (Fraction(exact._mode_squared(target_mode)), Fraction()),
            )
            if enstrophy
            else target_value
        )
        conjugate = exact._vector_conjugate(paired_target)
        for left_mode, left_value in left.items():
            right_mode = _subtract_mode(target_mode, left_mode)
            right_value = right.get(right_mode)
            if right_value is None:
                continue
            curl = exact._vector_scale(
                exact._vector_cross(exact._mode_vector(right_mode), right_value),
                exact.IMAGINARY_UNIT,
            )
            total = exact._gaussian_add(
                total,
                exact._vector_dot(conjugate, exact._vector_cross(left_value, curl)),
            )
    return moving._real(exact._gaussian_scale(total, Fraction(1, tail_generator.COMMON_DILATION)))


def _fourth_nonlinear_pair(
    target: ExactField,
    coefficients: FieldSeries,
    *,
    enstrophy: bool,
) -> Rational:
    return sum(
        (
            _q_target_pair(
                target,
                coefficients[left_degree],
                coefficients[4 - left_degree],
                enstrophy=enstrophy,
            )
            for left_degree in range(5)
        ),
        start=Fraction(),
    )


def _normalized_nonlinear(coefficients: FieldSeries) -> FieldSeries:
    return tuple(
        moving._add(
            tail_generator._scale(coefficients[degree + 1], Fraction(degree + 1)),
            tail_generator._scale(
                moving._lambda(coefficients[degree]),
                Fraction(1, tail_generator.COMMON_DILATION**2),
            ),
        )
        for degree in range(4)
    )


def _primitive_series(coefficients: FieldSeries, cutoff: PositiveInteger) -> PrimitiveSeries:
    nonlinear = _normalized_nonlinear(coefficients)
    low = tuple(low_projection._sharp_low(field, cutoff) for field in coefficients)
    energy = tuple(value / 2 for value in _series_pair(low, low, 0))
    enstrophy = _series_pair(coefficients, coefficients, 1)
    palinstrophy = _series_pair(coefficients, coefficients, 2)
    stretching_values: list[Rational] = []
    flux_values: list[Rational] = []
    for degree in range(5):
        stretching = sum(
            (
                _weighted_inner(coefficients[left_degree], nonlinear[degree - left_degree], 1)
                for left_degree in range(degree + 1)
                if degree - left_degree < len(nonlinear)
            ),
            start=Fraction(),
        )
        flux = sum(
            (
                _weighted_inner(low[left_degree], nonlinear[degree - left_degree], 0)
                for left_degree in range(degree + 1)
                if degree - left_degree < len(nonlinear)
            ),
            start=Fraction(),
        )
        if degree == 4:
            stretching += _fourth_nonlinear_pair(coefficients[0], coefficients, enstrophy=True)
            flux += _fourth_nonlinear_pair(low[0], coefficients, enstrophy=False)
        stretching_values.append(stretching)
        flux_values.append(flux)
    return energy, enstrophy, palinstrophy, tuple(stretching_values), tuple(flux_values)


def _primitive_digest(primitives: PrimitiveSeries) -> Digest:
    digest = hashlib.sha256()
    for series in primitives:
        for value in series:
            digest.update(f"{value.numerator}/{value.denominator};".encode())
    return digest.hexdigest()


def _physical_primitive_series(primitives: PrimitiveSeries) -> PrimitiveSeries:
    energy, enstrophy, palinstrophy, stretching, flux = primitives
    dilation = tail_generator.COMMON_DILATION
    return (
        tuple(dilation**2 * value for value in energy),
        tuple(dilation**2 * value for value in enstrophy),
        tuple(dilation**2 * value for value in palinstrophy),
        tuple(dilation**4 * value for value in stretching),
        tuple(dilation**4 * value for value in flux),
    )


def _high_remainders(
    wiener: tail_generator.WienerTable,
    time: PositiveRational,
) -> ErrorQuintet:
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
    dilation = tail_generator.COMMON_DILATION
    return (
        dilation**2 * quadratic_zero / 2,
        dilation**4 * quadratic_two_zero,
        dilation**6 * quadratic_two,
        dilation**6 * cubic,
        dilation**4 * cubic,
    )


def _local_tail(
    tail: tail_generator.TwoScaleP4Certificate,
    time: PositiveRational,
) -> PositiveRational:
    forcing = sum(
        (
            moment * time ** (degree + 1) / (degree + 1)
            for degree, moment in enumerate(tail.residual_moments, start=4)
        ),
        start=Fraction(),
    )
    denominator = 1 - (tail.mixing_cap + Fraction(1, 4)) * time
    if denominator <= 0:
        raise ValueError("the local state-tail denominator did not close")
    normalized_tail = forcing / denominator
    if normalized_tail >= tail.bootstrap_threshold:
        raise ValueError("the local state-tail bootstrap did not close")
    return normalized_tail


def _transfer_errors(
    tail: tail_generator.TwoScaleP4Certificate,
    time: PositiveRational,
) -> ErrorQuintet:
    dilation = tail.common_dilation
    physical_error = dilation * _local_tail(tail, time)
    physical_center = dilation * sum(
        (moment * time**order for order, moment in enumerate(tail.wiener[2])),
        start=Fraction(),
    )
    quadratic = 2 * physical_center * physical_error + physical_error**2
    cubic = (
        3 * physical_center**2 * physical_error
        + 3 * physical_center * physical_error**2
        + physical_error**3
    )
    return (
        quadratic / 2,
        dilation**2 * quadratic,
        dilation**4 * quadratic,
        dilation**3 * tail.lattice_constant * cubic,
        dilation * tail.lattice_constant * cubic,
    )


def _symmetric_error(value: PositiveRational) -> Interval:
    return -value, value


def _primitive_intervals(
    primitives: PrimitiveSeries,
    tail: tail_generator.TwoScaleP4Certificate,
    domain: Interval,
) -> PrimitiveIntervals:
    physical_series = _physical_primitive_series(primitives)
    high = _high_remainders(tail.wiener, domain[1])
    transfer = _transfer_errors(tail, domain[1])
    values = tuple(
        interval._add_intervals(
            interval._add_intervals(
                interval._polynomial_interval(series, domain),
                _symmetric_error(high_error),
            ),
            _symmetric_error(transfer_error),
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
    signal = interval._subtract_intervals(
        interval._scale_interval(
            interval._multiply_intervals(stretching, energy),
            Fraction(2),
        ),
        interval._multiply_intervals(flux, enstrophy),
    )
    gamma = interval._subtract_intervals(
        interval._multiply_intervals(palinstrophy, signal),
        interval._multiply_intervals(interval._square_interval(enstrophy), stretching),
    )
    return signal, gamma


def _p2_interval(primitives: PrimitiveIntervals, cutoff: PositiveInteger) -> Interval:
    return interval._subtract_intervals(
        interval._scale_interval(primitives[1], Fraction(cutoff**2)),
        primitives[2],
    )


def _slab(
    name: SlabName,
    domain: Interval,
    cutoff: PositiveInteger,
    primitives: PrimitiveSeries,
    tail: tail_generator.TwoScaleP4Certificate,
) -> DiagnosticSlab:
    primitive_intervals = _primitive_intervals(primitives, tail, domain)
    signal, gamma = _diagnostic_intervals(primitive_intervals)
    return DiagnosticSlab(
        name=name,
        cutoff=cutoff,
        domain=domain,
        high_remainders=_high_remainders(tail.wiener, domain[1]),
        transfer_errors=_transfer_errors(tail, domain[1]),
        primitives=primitive_intervals,
        signal=signal,
        gamma=gamma,
        p2=_p2_interval(primitive_intervals, cutoff),
    )


def _chart_from_primitives(
    name: ChartName,
    primitives: PrimitiveSeries,
    tail: tail_generator.TwoScaleP4Certificate,
) -> DiagnosticChart:
    cutoff, window = _chart_fingerprint(name)
    left_time, right_time = window
    return DiagnosticChart(
        name=name,
        cutoff=cutoff,
        window=window,
        primitive_digest=_primitive_digest(primitives),
        normalized_primitives=primitives,
        slabs=(
            _slab("left", (left_time, left_time), cutoff, primitives, tail),
            _slab("right", (right_time, right_time), cutoff, primitives, tail),
            _slab("bridge", window, cutoff, primitives, tail),
        ),
    )


def _chart(
    name: ChartName,
    coefficients: FieldSeries,
    tail: tail_generator.TwoScaleP4Certificate,
) -> DiagnosticChart:
    cutoff, _ = _chart_fingerprint(name)
    return _chart_from_primitives(name, _primitive_series(coefficients, cutoff), tail)


def _chart_closes(chart: DiagnosticChart) -> bool:
    left, right, bridge = chart.slabs
    return all(
        (
            left.gamma[0] > 0,
            right.gamma[1] < 0,
            bridge.primitives[1][0] > 0,
            bridge.primitives[2][0] > 0,
            bridge.primitives[3][0] > 0,
            bridge.signal[0] > 0,
            bridge.p2[0] > 0,
        )
    )


def _passage_closes(charts: tuple[DiagnosticChart, DiagnosticChart]) -> bool:
    return all(_chart_closes(chart) for chart in charts)


def _chart_stays_positive(chart: DiagnosticChart) -> bool:
    bridge = chart.slabs[2]
    return all(
        (
            bridge.primitives[1][0] > 0,
            bridge.primitives[2][0] > 0,
            bridge.primitives[3][0] > 0,
            bridge.signal[0] > 0,
            bridge.gamma[0] > 0,
            bridge.p2[0] > 0,
        )
    )


def _positive_windows(charts: tuple[DiagnosticChart, DiagnosticChart]) -> bool:
    return all(_chart_stays_positive(chart) for chart in charts)


def _compute_raw_ledger() -> RawDiagnosticsLedger:
    tail = _tail_certificate()
    coefficients = tail_generator._coefficients(tail_generator._derivatives())
    support_counts = tuple(len(field) for field in coefficients)
    field_digests = tuple(tail_generator._field_digest(field) for field in coefficients)
    if (support_counts, field_digests) != (tail.support_counts, tail.field_digests):
        raise ValueError("the diagnostic replay did not reproduce the tail fields")
    charts = (_chart("high", coefficients, tail), _chart("low", coefficients, tail))
    logging.info("primitive digests=%s", tuple(chart.primitive_digest for chart in charts))
    for chart in charts:
        left, right, bridge = chart.slabs
        logging.info(
            "%s signs left_H=%s right_H=%s bridge_X=%s P=%s T=%s G=%s P2=%s closes=%s",
            chart.name,
            float(left.gamma[0]),
            float(right.gamma[1]),
            float(bridge.primitives[1][0]),
            float(bridge.primitives[2][0]),
            float(bridge.primitives[3][0]),
            float(bridge.signal[0]),
            float(bridge.p2[0]),
            _chart_closes(chart),
        )
    return RawDiagnosticsLedger(
        schema_version=SCHEMA_VERSION,
        source_tail_digest=SOURCE_TAIL_DIGEST,
        support_counts=support_counts,
        field_digests=field_digests,
        worker_count=tail.worker_count,
        charts=charts,
        passage_closes=_passage_closes(charts),
        nonclaims=NONCLAIMS,
    )


def _build_raw_ledger() -> tuple[RawDiagnosticsLedger, tail_generator.RunMetrics]:
    started = perf_counter()
    monitor = tail_generator._start_memory_monitor()
    try:
        ledger = _compute_raw_ledger()
    finally:
        memory = tail_generator._stop_memory_monitor(monitor)
    metrics = tail_generator.RunMetrics(
        elapsed_seconds=Decimal(str(perf_counter() - started)),
        peak_reported_rss_bytes=tail_generator._peak_reported_rss_bytes(),
        peak_tree_rss_bytes=memory.peak_tree_rss_bytes,
        peak_tree_pss_bytes=memory.peak_tree_pss_bytes,
        memory_sample_interval_seconds=tail_generator.MEMORY_SAMPLE_INTERVAL,
        memory_sample_count=memory.sample_count,
        launch_memory_total_bytes=memory.launch_memory_total_bytes,
        launch_memory_available_bytes=memory.launch_memory_available_bytes,
        worker_count=tail_generator.WORKER_COUNT,
        python_version=platform.python_version(),
        platform_name=platform.platform(),
    )
    logging.info("run metrics=%s", metrics.model_dump())
    return ledger, metrics


def _write_scout(ledger_path: Path, metrics_path: Path) -> None:
    ledger, metrics = _build_raw_ledger()
    ledger_path.write_text(ledger.model_dump_json(indent=2) + "\n")
    metrics_path.write_text(metrics.model_dump_json(indent=2) + "\n")


def _write_certificate_from_scout(ledger_path: Path) -> None:
    certificate = TwoScaleDiagnosticsCertificate.model_validate_json(ledger_path.read_bytes())
    CERTIFICATE_PATH.write_text(certificate.model_dump_json(indent=2) + "\n")


def _write_certificate() -> None:
    ledger, _ = _build_raw_ledger()
    certificate = TwoScaleDiagnosticsCertificate.model_validate(ledger.model_dump())
    CERTIFICATE_PATH.write_text(certificate.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if len(sys.argv) == 4 and sys.argv[1] == SCOUT_FLAG:
        _write_scout(Path(sys.argv[2]), Path(sys.argv[3]))
    elif len(sys.argv) == 3 and sys.argv[1] == WRITE_FROM_SCOUT_FLAG:
        _write_certificate_from_scout(Path(sys.argv[2]))
    elif sys.argv[1:] == [WRITE_FLAG]:
        _write_certificate()
    else:
        raise SystemExit(
            "usage: b57_two_scale_p4_diagnostics_generator.py "
            "--scout LEDGER_PATH METRICS_PATH | --write-from-scout LEDGER_PATH | --write"
        )
