from __future__ import annotations

import hashlib
import logging
import os
import platform
import resource
import sys
from collections.abc import Iterable
from decimal import Decimal
from fractions import Fraction
from math import factorial
from multiprocessing import get_context
from multiprocessing.connection import Connection
from multiprocessing.process import BaseProcess
from pathlib import Path
from time import perf_counter
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.set_int_max_str_digits(0)
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))
sys.path.insert(0, str(REPOSITORY_ROOT / "src"))

import test_b55_periodic_dilation_recurrence_obstruction as dilation  # noqa: E402
import test_b56_attenuated_two_scale_launch as launch  # noqa: E402
import test_balanced_multiseed_second_jet_obstruction as b42  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402
import test_moving_normal_residual_sign_obstruction as moving  # noqa: E402

type Rational = Fraction
type ExactField = exact.ExactField
type FieldSeries = tuple[ExactField, ...]
type IndexedRange = tuple[int, int]
type WienerTable = tuple[tuple[Rational, ...], ...]
type Interval = tuple[Rational, Rational]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveDecimal = Annotated[Decimal, Field(gt=0)]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type PlatformName = Annotated[str, Field(min_length=1)]

SCHEMA_VERSION = "b57-two-scale-p4-v1"
SCALE = launch.SCALE
AMPLITUDE = launch.AMPLITUDE
COMMON_DILATION = launch.COMMON_DILATION
LOW_CUTOFF = launch.LOW_CUTOFF
HIGH_CUTOFF = launch.HIGH_CUTOFF
FAST_DOMAIN = (Fraction(1, 2_000_000_000), Fraction(13, 16_000_000_000))
SLOW_DOMAIN = (Fraction(1, 500_000_000), Fraction(13, 4_000_000_000))
HORIZON = SLOW_DOMAIN[1]
WORKER_COUNT = min(32, os.cpu_count() or 1)
TASK_MULTIPLIER = 4
MEMORY_SAMPLE_INTERVAL = Decimal("0.5")
ROUND_SCALE = 10**40
LATTICE_CONSTANT = dilation._lattice_constant(COMMON_DILATION)
NONLINEAR_CONSTANT = Fraction(5 * LATTICE_CONSTANT, 2)
BOOTSTRAP_THRESHOLD = Fraction(1, 4 * NONLINEAR_CONSTANT)
EXPECTED_SUPPORT_COUNTS = (44, 658, 7_478, 58_142, 341_258)
EXPECTED_FIELD_DIGESTS: tuple[Digest, ...] = (
    "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608",
    "d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df",
    "1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555",
    "585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a",
    "20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64",
)
EXPECTED_WIENER_DIGEST = "973dbec3395f316436a8d9d83a200f01e72193df3a17f87122203a4d436f7b29"
EXPECTED_CERTIFICATE_DIGEST = "42451755ee0aac6691fc996a9a7869eee251fd57c50e06cf192cdf77aa60139e"
CERTIFICATE_PATH = REPOSITORY_ROOT / "proofs" / "b57-two-scale-p4-certificate.json"
SCOUT_FLAG = "--scout"
WRITE_FLAG = "--write"
WRITE_FROM_SCOUT_FLAG = "--write-from-scout"
NONCLAIMS = (
    "no certified fast passage",
    "no certified slow passage",
    "no two-passage theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no global regularity theorem",
    "no Clay solution",
)


class RunMetrics(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    elapsed_seconds: PositiveDecimal
    peak_reported_rss_bytes: PositiveInteger
    peak_tree_rss_bytes: PositiveInteger
    peak_tree_pss_bytes: PositiveInteger
    memory_sample_interval_seconds: PositiveDecimal
    memory_sample_count: PositiveInteger
    launch_memory_total_bytes: PositiveInteger
    launch_memory_available_bytes: PositiveInteger
    worker_count: PositiveInteger
    python_version: PlatformName
    platform_name: PlatformName


class _MemoryMonitorResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    peak_tree_rss_bytes: PositiveInteger
    peak_tree_pss_bytes: PositiveInteger
    sample_count: PositiveInteger
    launch_memory_total_bytes: PositiveInteger
    launch_memory_available_bytes: PositiveInteger


class _TailValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    mixing_cap: PositiveRational
    residual_moments: tuple[PositiveRational, ...]
    forcing: PositiveRational
    stability_denominator: Rational
    normalized_tail: PositiveRational | None
    denominator_closes: bool
    bootstrap_closes: bool


class RawP4Ledger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Annotated[str, Field(pattern=r"^b57-two-scale-p4-v1$")]
    scale: PositiveInteger
    amplitude: PositiveRational
    common_dilation: PositiveInteger
    low_cutoff: PositiveInteger
    high_cutoff: PositiveInteger
    fast_domain: Interval
    slow_domain: Interval
    horizon: PositiveRational
    worker_count: PositiveInteger
    round_scale: PositiveInteger
    lattice_constant: PositiveInteger
    nonlinear_constant: PositiveRational
    bootstrap_threshold: PositiveRational
    support_counts: tuple[PositiveInteger, ...]
    field_digests: tuple[Digest, ...]
    wiener: WienerTable
    mixing_cap: PositiveRational
    residual_moments: tuple[PositiveRational, ...]
    forcing: PositiveRational
    stability_denominator: Rational
    normalized_tail: PositiveRational | None
    denominator_closes: bool
    bootstrap_closes: bool
    nonclaims: tuple[ScopeStatement, ...]


class TwoScaleP4Certificate(RawP4Ledger):
    @model_validator(mode="after")
    def reconstructs_the_exact_gate(self) -> Self:
        fingerprint = (
            self.schema_version,
            self.scale,
            self.amplitude,
            self.common_dilation,
            self.low_cutoff,
            self.high_cutoff,
            self.fast_domain,
            self.slow_domain,
            self.horizon,
            self.worker_count,
            self.round_scale,
            self.lattice_constant,
            self.nonlinear_constant,
            self.bootstrap_threshold,
        )
        if fingerprint != (
            SCHEMA_VERSION,
            SCALE,
            AMPLITUDE,
            COMMON_DILATION,
            LOW_CUTOFF,
            HIGH_CUTOFF,
            FAST_DOMAIN,
            SLOW_DOMAIN,
            HORIZON,
            WORKER_COUNT,
            ROUND_SCALE,
            LATTICE_CONSTANT,
            NONLINEAR_CONSTANT,
            BOOTSTRAP_THRESHOLD,
        ):
            raise ValueError("the predeclared p4 run fingerprint changed")
        if self.support_counts != EXPECTED_SUPPORT_COUNTS:
            raise ValueError("the exact p4 support sequence changed")
        if self.field_digests != EXPECTED_FIELD_DIGESTS:
            raise ValueError("the exact p4 field digests changed")
        if tuple(len(row) for row in self.wiener) != (5,) * 5:
            raise ValueError("the p4 Wiener ledger is incomplete")
        if _wiener_digest(self.wiener) != EXPECTED_WIENER_DIGEST:
            raise ValueError("the exact p4 Wiener table changed")
        expected_tail = _tail_values(self.wiener)
        if (
            self.mixing_cap,
            self.residual_moments,
            self.forcing,
            self.stability_denominator,
            self.normalized_tail,
            self.denominator_closes,
            self.bootstrap_closes,
        ) != (
            expected_tail.mixing_cap,
            expected_tail.residual_moments,
            expected_tail.forcing,
            expected_tail.stability_denominator,
            expected_tail.normalized_tail,
            expected_tail.denominator_closes,
            expected_tail.bootstrap_closes,
        ):
            raise ValueError("the p4 tail gate is inconsistent")
        if not self.denominator_closes or not self.bootstrap_closes or self.normalized_tail is None:
            raise ValueError("the p4 state-tail bootstrap did not close")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the p4 theorem boundary changed")
        return self


_WORKER_LEFT_ITEMS: tuple[tuple[exact.Mode, exact.ExactVector], ...] = ()
_WORKER_RIGHT: ExactField = {}
_WORKER_RIGHT_CURL: ExactField = {}
_WORKER_LINEARIZED = False


def _initialize_worker(
    left_items: tuple[tuple[exact.Mode, exact.ExactVector], ...],
    right: ExactField,
    right_curl: ExactField,
    linearized: bool,
) -> None:
    global _WORKER_LEFT_ITEMS, _WORKER_RIGHT, _WORKER_RIGHT_CURL, _WORKER_LINEARIZED
    _WORKER_LEFT_ITEMS = left_items
    _WORKER_RIGHT = right
    _WORKER_RIGHT_CURL = right_curl
    _WORKER_LINEARIZED = linearized


def _worker(indexed_range: IndexedRange) -> ExactField:
    start, stop = indexed_range
    left = dict(_WORKER_LEFT_ITEMS[start:stop])
    raw = exact._cross_convolution(left, _WORKER_RIGHT_CURL)
    if _WORKER_LINEARIZED:
        raw = exact._field_add(
            raw,
            exact._cross_convolution(_WORKER_RIGHT, exact._field_curl(left)),
        )
    return exact._project_field(raw)


def _ranges(length: NonnegativeInteger) -> tuple[IndexedRange, ...]:
    if length == 0:
        return ()
    task_count = min(length, WORKER_COUNT * TASK_MULTIPLIER)
    chunk_size = (length + task_count - 1) // task_count
    return tuple((start, min(start + chunk_size, length)) for start in range(0, length, chunk_size))


def _parallel_bilinear(
    left: ExactField,
    right: ExactField,
    *,
    linearized: bool,
) -> ExactField:
    left_items = tuple(left.items())
    ranges = _ranges(len(left_items))
    if not ranges:
        return {}
    context = get_context("fork")
    with context.Pool(
        processes=min(WORKER_COUNT, len(ranges)),
        initializer=_initialize_worker,
        initargs=(left_items, right, exact._field_curl(right), linearized),
    ) as pool:
        partials = pool.map(_worker, ranges)
    result: ExactField = {}
    for partial in partials:
        result = moving._add(result, partial)
    return result


def _parallel_linearized(left: ExactField, right: ExactField) -> ExactField:
    return _parallel_bilinear(left, right, linearized=True)


def _scale(field: ExactField, factor: Rational) -> ExactField:
    return moving._scale(field, factor)


def _field_digest(field: ExactField) -> Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _wiener_digest(wiener: WienerTable) -> Digest:
    digest = hashlib.sha256()
    for row in wiener:
        for value in row:
            digest.update(f"{value.numerator}/{value.denominator};".encode())
    return digest.hexdigest()


def _initial() -> ExactField:
    return launch._composite(AMPLITUDE)


def _derivatives() -> FieldSeries:
    initial = _initial()
    first = b42._actual_first(initial)
    logging.info("derivative 1 support=%s", len(first))
    second = b42._actual_second(initial, first)
    logging.info("derivative 2 support=%s", len(second))
    third = moving._add(
        _parallel_linearized(first, first),
        _parallel_linearized(initial, second),
        _scale(moving._lambda(second), Fraction(-1)),
    )
    logging.info("derivative 3 support=%s", len(third))
    fourth = moving._add(
        _scale(_parallel_linearized(first, second), Fraction(3)),
        _parallel_linearized(initial, third),
        _scale(moving._lambda(third), Fraction(-1)),
    )
    logging.info("derivative 4 support=%s", len(fourth))
    return initial, first, second, third, fourth


def _coefficients(derivatives: FieldSeries) -> FieldSeries:
    return tuple(
        _scale(
            derivative,
            Fraction(1, COMMON_DILATION ** (2 * order + 1) * factorial(order)),
        )
        for order, derivative in enumerate(derivatives)
    )


def _low_order_coefficients() -> FieldSeries:
    initial = _initial()
    first = b42._actual_first(initial)
    second = b42._actual_second(initial, first)
    return _coefficients((initial, first, second))


def _vector_box_norm(value: exact.ExactVector) -> Rational:
    return sum(
        (abs(component[0]) + abs(component[1]) for component in value),
        start=Fraction(),
    )


def _upper_sum(values: Iterable[Rational]) -> Rational:
    total = 0
    for value in values:
        if not isinstance(value, Fraction) or value < 0:
            raise TypeError("upper-sum terms must be nonnegative Fractions")
        quotient, remainder = divmod(value.numerator * ROUND_SCALE, value.denominator)
        total += quotient + int(remainder != 0)
    return Fraction(total, ROUND_SCALE)


def _wiener(field: ExactField, power: NonnegativeInteger) -> Rational:
    return _upper_sum(
        (
            (1 + Fraction(sum(map(abs, mode)), COMMON_DILATION)) ** power * _vector_box_norm(value)
            for mode, value in field.items()
        )
    )


def _wiener_table(coefficients: FieldSeries) -> WienerTable:
    return tuple(tuple(_wiener(field, power) for field in coefficients) for power in range(5))


def _mixing_cap(wiener: WienerTable) -> PositiveRational:
    return 2 * sum(
        (moment * HORIZON**order for order, moment in enumerate(wiener[3])),
        start=Fraction(),
    )


def _residual_moments(wiener: WienerTable) -> tuple[PositiveRational, ...]:
    wiener_two = wiener[2]
    wiener_three = wiener[3]
    moments: list[PositiveRational] = []
    for degree in range(4, 9):
        value = wiener[4][4] if degree == 4 else Fraction()
        value += 3 * sum(
            (
                wiener_two[left] * wiener_three[degree - left]
                for left in range(5)
                if 0 <= degree - left < 5
            ),
            start=Fraction(),
        )
        moments.append(value)
    return tuple(moments)


def _forcing(residual_moments: tuple[PositiveRational, ...]) -> PositiveRational:
    return sum(
        (
            moment * HORIZON ** (degree + 1) / (degree + 1)
            for degree, moment in enumerate(residual_moments, start=4)
        ),
        start=Fraction(),
    )


def _tail_values(wiener: WienerTable) -> _TailValues:
    mixing_cap = _mixing_cap(wiener)
    residual_moments = _residual_moments(wiener)
    forcing = _forcing(residual_moments)
    denominator = 1 - (mixing_cap + Fraction(1, 4)) * HORIZON
    denominator_closes = denominator > 0
    normalized_tail = forcing / denominator if denominator_closes else None
    bootstrap_closes = normalized_tail is not None and normalized_tail < BOOTSTRAP_THRESHOLD
    return _TailValues(
        mixing_cap=mixing_cap,
        residual_moments=residual_moments,
        forcing=forcing,
        stability_denominator=denominator,
        normalized_tail=normalized_tail,
        denominator_closes=denominator_closes,
        bootstrap_closes=bootstrap_closes,
    )


def _descendant_pids(root_pid: PositiveInteger) -> set[PositiveInteger]:
    parent_by_pid: dict[PositiveInteger, NonnegativeInteger] = {}
    for status_path in Path("/proc").glob("[0-9]*/status"):
        try:
            lines = status_path.read_text().splitlines()
            pid = int(status_path.parent.name)
            parent_line = next(line for line in lines if line.startswith("PPid:"))
            parent_by_pid[pid] = int(parent_line.split()[1])
        except (FileNotFoundError, PermissionError, StopIteration, ValueError):
            continue
    descendants: set[PositiveInteger] = {root_pid}
    changed = True
    while changed:
        changed = False
        for pid, parent_pid in parent_by_pid.items():
            if parent_pid in descendants and pid not in descendants:
                descendants.add(pid)
                changed = True
    return descendants


def _process_memory_bytes(pid: PositiveInteger) -> tuple[NonnegativeInteger, NonnegativeInteger]:
    rss_kib = 0
    pss_kib = 0
    for line in (Path("/proc") / str(pid) / "smaps_rollup").read_text().splitlines():
        if line.startswith("Rss:"):
            rss_kib = int(line.split()[1])
        elif line.startswith("Pss:"):
            pss_kib = int(line.split()[1])
    return 1024 * rss_kib, 1024 * pss_kib


def _tree_memory_bytes(root_pid: PositiveInteger) -> tuple[NonnegativeInteger, NonnegativeInteger]:
    rss_bytes = 0
    pss_bytes = 0
    for pid in _descendant_pids(root_pid):
        try:
            process_rss, process_pss = _process_memory_bytes(pid)
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        rss_bytes += process_rss
        pss_bytes += process_pss
    return rss_bytes, pss_bytes


def _launch_memory_bytes() -> tuple[PositiveInteger, PositiveInteger]:
    total_kib = 0
    available_kib = 0
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemTotal:"):
            total_kib = int(line.split()[1])
        elif line.startswith("MemAvailable:"):
            available_kib = int(line.split()[1])
    if total_kib <= 0 or available_kib <= 0:
        raise ValueError("the launch memory ledger is unavailable")
    return 1024 * total_kib, 1024 * available_kib


def _monitor_memory(root_pid: PositiveInteger, connection: Connection) -> None:
    launch_total, launch_available = _launch_memory_bytes()
    peak_rss = 0
    peak_pss = 0
    sample_count = 0
    while True:
        rss_bytes, pss_bytes = _tree_memory_bytes(root_pid)
        peak_rss = max(peak_rss, rss_bytes)
        peak_pss = max(peak_pss, pss_bytes)
        sample_count += 1
        if connection.poll(float(MEMORY_SAMPLE_INTERVAL)):
            connection.recv()
            break
    result = _MemoryMonitorResult(
        peak_tree_rss_bytes=peak_rss,
        peak_tree_pss_bytes=peak_pss,
        sample_count=sample_count,
        launch_memory_total_bytes=launch_total,
        launch_memory_available_bytes=launch_available,
    )
    connection.send(result.model_dump())
    connection.close()


def _start_memory_monitor() -> tuple[BaseProcess, Connection]:
    context = get_context("fork")
    parent_connection, child_connection = context.Pipe()
    process = context.Process(target=_monitor_memory, args=(os.getpid(), child_connection))
    process.start()
    child_connection.close()
    return process, parent_connection


def _stop_memory_monitor(handle: tuple[BaseProcess, Connection]) -> _MemoryMonitorResult:
    process, connection = handle
    connection.send(True)
    result = _MemoryMonitorResult.model_validate(connection.recv())
    connection.close()
    process.join()
    if process.exitcode != 0:
        raise RuntimeError("the memory monitor did not exit cleanly")
    return result


def _peak_reported_rss_bytes() -> PositiveInteger:
    self_peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    child_peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    return 1024 * max(self_peak, child_peak)


def _compute_raw_ledger() -> RawP4Ledger:
    coefficients = _coefficients(_derivatives())
    support_counts = tuple(len(field) for field in coefficients)
    field_digests = tuple(_field_digest(field) for field in coefficients)
    logging.info("coefficient supports=%s", support_counts)
    logging.info("field digests=%s", field_digests)
    wiener = _wiener_table(coefficients)
    logging.info("W2=%s", tuple(float(value) for value in wiener[2]))
    tail = _tail_values(wiener)
    return RawP4Ledger(
        schema_version=SCHEMA_VERSION,
        scale=SCALE,
        amplitude=AMPLITUDE,
        common_dilation=COMMON_DILATION,
        low_cutoff=LOW_CUTOFF,
        high_cutoff=HIGH_CUTOFF,
        fast_domain=FAST_DOMAIN,
        slow_domain=SLOW_DOMAIN,
        horizon=HORIZON,
        worker_count=WORKER_COUNT,
        round_scale=ROUND_SCALE,
        lattice_constant=LATTICE_CONSTANT,
        nonlinear_constant=NONLINEAR_CONSTANT,
        bootstrap_threshold=BOOTSTRAP_THRESHOLD,
        support_counts=support_counts,
        field_digests=field_digests,
        wiener=wiener,
        mixing_cap=tail.mixing_cap,
        residual_moments=tail.residual_moments,
        forcing=tail.forcing,
        stability_denominator=tail.stability_denominator,
        normalized_tail=tail.normalized_tail,
        denominator_closes=tail.denominator_closes,
        bootstrap_closes=tail.bootstrap_closes,
        nonclaims=NONCLAIMS,
    )


def _build_raw_ledger() -> tuple[RawP4Ledger, RunMetrics]:
    started = perf_counter()
    monitor = _start_memory_monitor()
    try:
        ledger = _compute_raw_ledger()
    finally:
        memory = _stop_memory_monitor(monitor)
    elapsed = Decimal(str(perf_counter() - started))
    metrics = RunMetrics(
        elapsed_seconds=elapsed,
        peak_reported_rss_bytes=_peak_reported_rss_bytes(),
        peak_tree_rss_bytes=memory.peak_tree_rss_bytes,
        peak_tree_pss_bytes=memory.peak_tree_pss_bytes,
        memory_sample_interval_seconds=MEMORY_SAMPLE_INTERVAL,
        memory_sample_count=memory.sample_count,
        launch_memory_total_bytes=memory.launch_memory_total_bytes,
        launch_memory_available_bytes=memory.launch_memory_available_bytes,
        worker_count=WORKER_COUNT,
        python_version=platform.python_version(),
        platform_name=platform.platform(),
    )
    logging.info("mixing_cap=%s", float(ledger.mixing_cap))
    logging.info("residual=%s", tuple(float(value) for value in ledger.residual_moments))
    logging.info(
        "forcing=%s denominator=%s",
        float(ledger.forcing),
        float(ledger.stability_denominator),
    )
    logging.info(
        "normalized_tail=%s bootstrap_closes=%s",
        ledger.normalized_tail,
        ledger.bootstrap_closes,
    )
    logging.info("run metrics=%s", metrics.model_dump())
    return ledger, metrics


def _write_scout(ledger_path: Path, metrics_path: Path) -> None:
    ledger, metrics = _build_raw_ledger()
    ledger_path.write_text(ledger.model_dump_json(indent=2) + "\n")
    metrics_path.write_text(metrics.model_dump_json(indent=2) + "\n")


def _write_certificate_from_scout(ledger_path: Path) -> None:
    raw = RawP4Ledger.model_validate_json(ledger_path.read_bytes())
    payload = raw.model_dump()
    payload.update(_tail_values(raw.wiener).model_dump())
    certificate = TwoScaleP4Certificate.model_validate(payload)
    CERTIFICATE_PATH.write_text(certificate.model_dump_json(indent=2) + "\n")


def _write_certificate() -> None:
    ledger, _ = _build_raw_ledger()
    certificate = TwoScaleP4Certificate.model_validate(ledger.model_dump())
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
            "usage: b57_two_scale_p4_generator.py "
            "--scout LEDGER_PATH METRICS_PATH | --write-from-scout LEDGER_PATH | --write"
        )
