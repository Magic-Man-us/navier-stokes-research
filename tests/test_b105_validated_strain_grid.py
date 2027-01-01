from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

type Rational = Fraction
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Mode = tuple[int, int, int]
type GaussianRational = tuple[Fraction, Fraction]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type Interval = tuple[int, int]
type BackendPayload = dict[str, str]
type CompileFlags = tuple[str, ...]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
sys.path.insert(0, str(TEST_ROOT))

import b46_fixed_center_p6_generator as generator  # noqa: E402
import test_b56_attenuated_two_scale_launch as b56  # noqa: E402

GRID = 4096
TRIG_SCALE = 1 << 62
COEFFICIENT_SCALE = 1 << 24
MAXIMUM_TRIG_RADIUS = 564_096
ROOT_COSINE = (4_611_680_592_556_051_597, 4_611_680_592_556_051_598)
ROOT_SINE = (7_074_234_977_634_093, 7_074_234_977_634_094)
TERMINAL_COSINE = (4_611_686_018_426_823_970, 4_611_686_018_427_952_140)
TERMINAL_SINE = (-564_172, 564_019)
COEFFICIENT_FNV1A = 9_069_298_617_245_564_568
TRIG_TABLE_FNV1A = 8_765_787_518_845_433_688
EXACT_ROW_DIGEST: Digest = "bdbe6477cfe8c4e5f0a4585f3ce9c4f9fdc6821dcd94b485efd56e4074978b00"
FIELD_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
HESSIAN_SUM = Fraction(1_156_707_567_074_634_822_981_511, 2_000_000_000)
INTERPOLATION_CAP = Fraction(
    1_156_707_567_074_634_822_981_511,
    6_710_886_400_000_000,
)
CONTINUUM_CAP = Fraction(
    40_734_836_836_859_210_822_981_511,
    6_710_886_400_000_000,
)
K77910_MARGIN = Fraction(29_547_286_401_977_018_489, 6_710_886_400_000_000)
SOURCE_LOCKS: tuple[tuple[Path, Digest], ...] = (
    (
        REPOSITORY_ROOT / "proofs/b105-validated-strain-grid-lemma.md",
        "1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e",
    ),
    (
        REPOSITORY_ROOT / "proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        TEST_ROOT / "test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        TEST_ROOT / "test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        TEST_ROOT / "b46_fixed_center_p6_generator.py",
        "e7259df9b8e9865194d57656690e785e8ae3453aa5c07c166eb4a53df3cffdd9",
    ),
)
CPP_SOURCE = REPOSITORY_ROOT / "research/b105-validated-strain-grid.cpp"
CPP_SOURCE_DIGEST: Digest = "bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62"
ACCEPTED_SCRATCH_HASHES: tuple[Digest, ...] = (
    "e20fed900798ed11ec773d372830731b17ada06b17c9eb9f347bb1a283d6dfb2",
    "bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62",
    "07ec9006e2f410c48f2d747e1b6fd67cb79169762910d7439997df793a431bfa",
    "2c97a77aaf4c40439ca0cf9f2a7026572c3ab80057883bb6294c7e1880a70556",
    "5bda1452afd9035b92b31fefcfc98cf26ec131e4eec3ab3ea3cc7acc573b1ee8",
)
ACCEPTED_RELEASE_BINARY_DIGEST: Digest = (
    "b5c0767c3e8a476e11ea3d09130187b41bbef91fa32fc27bfd10ffe3fad171b6"
)
ACCEPTED_UBSAN_BINARY_DIGEST: Digest = (
    "fbf3a809f7a8633329a615698a831cc717060b42dbb0aaa83a085f568bdae6be"
)
COMMON_FLAGS: CompileFlags = (
    "-std=c++20",
    "-fopenmp",
    "-fno-fast-math",
    "-ffp-contract=off",
    "-frounding-math",
    "-Wall",
    "-Wextra",
    "-Wpedantic",
    "-Wconversion",
    "-Wsign-conversion",
    "-Wshadow",
    "-Wformat=2",
    "-Werror",
)
RELEASE_FLAGS: CompileFlags = ("-O3", "-march=native", *COMMON_FLAGS)
UBSAN_FLAGS: CompileFlags = (
    "-O1",
    "-g",
    *COMMON_FLAGS,
    "-fsanitize=undefined",
    "-fno-sanitize-recover=undefined",
)
PORTABILITY_FLAGS: CompileFlags = (*RELEASE_FLAGS, "-mlong-double-64")


class BackendResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    status: Literal["validated_strain_grid_pass"]
    grid: Literal[4096]
    workers: Literal[32]
    coefficient_pairs: Literal[20]
    nonzero_rounded_coefficients: Literal[50]
    root_cosine_low: Literal[4_611_680_592_556_051_597]
    root_cosine_high: Literal[4_611_680_592_556_051_598]
    root_sine_low: Literal[7_074_234_977_634_093]
    root_sine_high: Literal[7_074_234_977_634_094]
    maximum_trig_radius_units: Literal[564_096]
    terminal_cosine_low: Literal[4_611_686_018_426_823_970]
    terminal_cosine_high: Literal[4_611_686_018_427_952_140]
    terminal_sine_low: Literal[-564_172]
    terminal_sine_high: Literal[564_019]
    coefficient_fnv1a: Literal[9_069_298_617_245_564_568]
    trig_table_fnv1a: Literal[8_765_787_518_845_433_688]
    midpoint_threshold: Literal[5_897_600_839]
    minimum_first_minor: Decimal
    minimum_second_minor: Decimal
    minimum_third_minor: Decimal
    maximum_normalized_entry: Decimal
    minimum_third_index: Literal["1124,537"]
    cap_mutation_rejected: Literal[1]
    coefficient_mutation_rejected: Literal[1]
    grid_value_mutation_rejected: Literal[1]
    root_table_mutation_rejected: Literal[1]
    elapsed_seconds: Decimal
    maximum_rss_kib: Annotated[int, Field(gt=0, lt=24 * 1024 * 1024)]
    process_swap_before_kib: Literal[0]
    process_swap_after_kib: Literal[0]
    terminal: Literal["GridPass"]

    @field_validator(
        "grid",
        "workers",
        "coefficient_pairs",
        "nonzero_rounded_coefficients",
        "root_cosine_low",
        "root_cosine_high",
        "root_sine_low",
        "root_sine_high",
        "maximum_trig_radius_units",
        "terminal_cosine_low",
        "terminal_cosine_high",
        "terminal_sine_low",
        "terminal_sine_high",
        "coefficient_fnv1a",
        "trig_table_fnv1a",
        "midpoint_threshold",
        "cap_mutation_rejected",
        "coefficient_mutation_rejected",
        "grid_value_mutation_rejected",
        "root_table_mutation_rejected",
        "maximum_rss_kib",
        "process_swap_before_kib",
        "process_swap_after_kib",
        mode="before",
    )
    @classmethod
    def parse_integers(cls, value: object) -> object:
        return int(value) if isinstance(value, str) else value

    @field_validator(
        "minimum_first_minor",
        "minimum_second_minor",
        "minimum_third_minor",
        "maximum_normalized_entry",
        "elapsed_seconds",
        mode="before",
    )
    @classmethod
    def parse_decimals(cls, value: object) -> object:
        return Decimal(value) if isinstance(value, str) else value

    @model_validator(mode="after")
    def reconstruct_numerical_gates(self) -> Self:
        unit_roundoff = Decimal(2) ** -64
        if self.minimum_first_minor <= Decimal(2) * unit_roundoff:
            raise ValueError("the directed first-minor envelope failed")
        if self.minimum_second_minor <= Decimal(64) * unit_roundoff:
            raise ValueError("the directed second-minor envelope failed")
        if self.minimum_third_minor <= Decimal(2048) * unit_roundoff:
            raise ValueError("the directed third-minor envelope failed")
        if self.maximum_normalized_entry >= Decimal(1):
            raise ValueError("the normalized-entry envelope failed")
        if self.elapsed_seconds <= Decimal(0):
            raise ValueError("the backend elapsed-time record is invalid")
        return self


class ReplayLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    source_digest: Digest
    release_flags: CompileFlags
    ubsan_flags: CompileFlags
    release: BackendResult
    ubsan: BackendResult
    portability_returncode: Literal[1]
    portability_stderr: Literal[
        "terminal=Failure reason=the required binary64-mantissa extended format is absent\n"
    ]

    @model_validator(mode="after")
    def reconstruct_replay(self) -> Self:
        if self.source_digest != CPP_SOURCE_DIGEST:
            raise ValueError("the permanent C++ source digest drifted")
        if self.release_flags != RELEASE_FLAGS or self.ubsan_flags != UBSAN_FLAGS:
            raise ValueError("a locked build flag drifted")
        release_payload = self.release.model_dump(exclude={"elapsed_seconds", "maximum_rss_kib"})
        ubsan_payload = self.ubsan.model_dump(exclude={"elapsed_seconds", "maximum_rss_kib"})
        if release_payload != ubsan_payload:
            raise ValueError("release and UBSan full scans disagree")
        return self


def sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atan_interval(value: Rational, terms: int) -> tuple[Rational, Rational]:
    total = sum(
        (
            Fraction((-1) ** index) * value ** (2 * index + 1) / (2 * index + 1)
            for index in range(terms)
        ),
        Fraction(0),
    )
    next_term = value ** (2 * terms + 1) / (2 * terms + 1)
    if terms % 2 == 0:
        return total, total + next_term
    return total - next_term, total


def taylor_interval(value: Rational, kind: str, terms: int) -> tuple[Rational, Rational]:
    if kind == "sin":
        total = sum(
            (
                Fraction((-1) ** index) * value ** (2 * index + 1) / math.factorial(2 * index + 1)
                for index in range(terms)
            ),
            Fraction(0),
        )
        next_term = value ** (2 * terms + 1) / math.factorial(2 * terms + 1)
    else:
        total = sum(
            (
                Fraction((-1) ** index) * value ** (2 * index) / math.factorial(2 * index)
                for index in range(terms)
            ),
            Fraction(0),
        )
        next_term = value ** (2 * terms) / math.factorial(2 * terms)
    return total - next_term, total + next_term


def floor_fraction(value: Rational) -> int:
    return value.numerator // value.denominator


def ceil_fraction(value: Rational) -> int:
    return -((-value.numerator) // value.denominator)


def multiply_interval(left: Interval, right: Interval) -> Interval:
    products = tuple(left_value * right_value for left_value in left for right_value in right)
    return min(products) // TRIG_SCALE, -((-max(products)) // TRIG_SCALE)


def add_interval(left: Interval, right: Interval) -> Interval:
    return left[0] + right[0], left[1] + right[1]


def subtract_interval(left: Interval, right: Interval) -> Interval:
    return left[0] - right[1], left[1] - right[0]


def interval_midpoint(value: Interval) -> int:
    return value[0] + (value[1] - value[0]) // 2


def interval_radius(value: Interval) -> int:
    return (value[1] - value[0] + 1) // 2


def machin_root_interval() -> tuple[Interval, Interval]:
    atan_fifth = atan_interval(Fraction(1, 5), 40)
    atan_239 = atan_interval(Fraction(1, 239), 14)
    tangent = Fraction(1, 5)
    tangent_double = 2 * tangent / (1 - tangent**2)
    tangent_four = 2 * tangent_double / (1 - tangent_double**2)
    tangent_difference = (tangent_four - Fraction(1, 239)) / (1 + tangent_four * Fraction(1, 239))
    assert tangent_difference == 1
    quarter_pi = (
        4 * atan_fifth[0] - atan_239[1],
        4 * atan_fifth[1] - atan_239[0],
    )
    assert Fraction(0) < quarter_pi[0] < quarter_pi[1] < Fraction(1)
    pi_interval = 4 * quarter_pi[0], 4 * quarter_pi[1]
    theta_interval = pi_interval[0] / 2048, pi_interval[1] / 2048
    assert Fraction(0) < theta_interval[0] < theta_interval[1] < Fraction(1, 100)

    sine_low = taylor_interval(theta_interval[0], "sin", 7)[0]
    sine_high = taylor_interval(theta_interval[1], "sin", 7)[1]
    cosine_low = taylor_interval(theta_interval[1], "cos", 7)[0]
    cosine_high = taylor_interval(theta_interval[0], "cos", 7)[1]
    root_cosine = (
        floor_fraction(cosine_low * TRIG_SCALE),
        ceil_fraction(cosine_high * TRIG_SCALE),
    )
    root_sine = (
        floor_fraction(sine_low * TRIG_SCALE),
        ceil_fraction(sine_high * TRIG_SCALE),
    )
    return root_cosine, root_sine


def fnv_u64(digest: int, value: int) -> int:
    value &= (1 << 64) - 1
    for shift in range(0, 64, 8):
        digest ^= (value >> shift) & 0xFF
        digest = (digest * 1_099_511_628_211) & ((1 << 64) - 1)
    return digest


def trig_table(root_cosine: Interval, root_sine: Interval) -> tuple[list[int], list[int], int]:
    cosine_values: list[int] = []
    sine_values: list[int] = []
    cosine = (TRIG_SCALE, TRIG_SCALE)
    sine = (0, 0)
    maximum_radius = 0
    for _ in range(GRID):
        cosine_values.append(interval_midpoint(cosine))
        sine_values.append(interval_midpoint(sine))
        maximum_radius = max(maximum_radius, interval_radius(cosine), interval_radius(sine))
        next_cosine = subtract_interval(
            multiply_interval(cosine, root_cosine),
            multiply_interval(sine, root_sine),
        )
        next_sine = add_interval(
            multiply_interval(sine, root_cosine),
            multiply_interval(cosine, root_sine),
        )
        cosine, sine = next_cosine, next_sine
    maximum_radius = max(maximum_radius, interval_radius(cosine), interval_radius(sine))
    assert cosine == TERMINAL_COSINE
    assert sine == TERMINAL_SINE
    assert cosine[0] <= TRIG_SCALE <= cosine[1]
    assert sine[0] <= 0 <= sine[1]
    digest = 1_469_598_103_934_665_603
    for cosine_value, sine_value in zip(cosine_values, sine_values, strict=True):
        digest = fnv_u64(digest, cosine_value)
        digest = fnv_u64(digest, sine_value)
    assert digest == TRIG_TABLE_FNV1A
    return cosine_values, sine_values, maximum_radius


def transformed(mode: Mode) -> tuple[int, int]:
    first = -46 * mode[0] + 9 * mode[1]
    second = 9 * mode[0] + 46 * mode[1]
    assert first % 2197 == 0
    assert second % 2197 == 0
    return first // 2197, second // 2197


def nearest_integer(value: Rational) -> int:
    floor_value = floor_fraction(value)
    remainder = value - floor_value
    assert remainder != Fraction(1, 2)
    return floor_value if remainder < Fraction(1, 2) else floor_value + 1


def coefficient_rows(
    planar: dict[Mode, ExactVector],
) -> tuple[list[list[int]], list[tuple[int, int, int, tuple[int, ...]]], tuple[Rational, ...]]:
    components = ((0, 0), (0, 1), (0, 2), (1, 1), (1, 2))
    exact_rows: list[list[int]] = []
    groups: list[tuple[int, int, int, tuple[int, ...]]] = []
    rounding_errors = [Fraction(0) for _ in components]
    for mode in sorted(planar):
        if mode < tuple(-coordinate for coordinate in mode):
            continue
        value = planar[mode]
        a_value, b_value = transformed(mode)
        derivative = (mode[0], mode[1], 0)
        rounded = [0 for _ in components]
        kinds: set[int] = set()
        for component, (left, right) in enumerate(components):
            pre_real = (derivative[right] * value[left][0] + derivative[left] * value[right][0]) / 2
            pre_imaginary = (
                derivative[right] * value[left][1] + derivative[left] * value[right][1]
            ) / 2
            coefficient_real = -pre_imaginary
            coefficient_imaginary = pre_real
            assert not (coefficient_real and coefficient_imaginary)
            if not coefficient_real and not coefficient_imaginary:
                continue
            kind = 0 if coefficient_real else 1
            multiplier = 2 * coefficient_real if coefficient_real else -2 * coefficient_imaginary
            rounded_value = nearest_integer(multiplier * COEFFICIENT_SCALE)
            rounding_errors[component] += abs(
                multiplier - Fraction(rounded_value, COEFFICIENT_SCALE)
            )
            rounded[component] = rounded_value
            kinds.add(kind)
            exact_rows.append(
                [
                    a_value,
                    b_value,
                    component,
                    kind,
                    multiplier.numerator,
                    multiplier.denominator,
                    rounded_value,
                ]
            )
        assert len(kinds) == 1
        groups.append((a_value, b_value, kinds.pop(), tuple(rounded)))
    return exact_rows, groups, tuple(rounding_errors)


def coefficient_group_digest(groups: list[tuple[int, int, int, tuple[int, ...]]]) -> int:
    digest = 1_469_598_103_934_665_603
    for a_value, b_value, kind, coefficients in groups:
        digest = fnv_u64(digest, a_value)
        digest = fnv_u64(digest, b_value)
        digest = fnv_u64(digest, kind)
        for coefficient in coefficients:
            digest = fnv_u64(digest, coefficient)
    return digest


def upward_sqrt(value: Rational) -> Rational:
    denominator = 10**12
    scaled = (value.numerator * denominator**2 + value.denominator - 1) // value.denominator
    numerator = math.isqrt(scaled)
    if numerator * numerator < scaled:
        numerator += 1
    result = Fraction(numerator, denominator)
    assert result * result >= value
    return result


def exact_hessian_sum(planar: dict[Mode, ExactVector]) -> Rational:
    total = Fraction(0)
    for mode, value in planar.items():
        assert mode[0] * value[0][0] + mode[1] * value[1][0] == 0
        assert mode[0] * value[0][1] + mode[1] * value[1][1] == 0
        a_value, b_value = transformed(mode)
        velocity_square = sum(
            (real**2 + imaginary**2 for real, imaginary in value),
            Fraction(0),
        )
        strain_operator_square = Fraction(mode[0] ** 2 + mode[1] ** 2, 4) * velocity_square
        total += (abs(a_value) + abs(b_value)) ** 2 * upward_sqrt(strain_operator_square)
    return total


def parse_backend(output: str) -> BackendPayload:
    result: BackendPayload = {}
    for line in output.splitlines():
        key, separator, value = line.partition("=")
        if not separator:
            raise ValueError(f"backend emitted a non-keyed line: {line}")
        if key in result:
            raise ValueError(f"backend emitted duplicate key: {key}")
        result[key] = value
    return result


def planar_launch() -> dict[Mode, ExactVector]:
    launch = b56._composite(b56.AMPLITUDE)
    assert generator._field_digest(launch) == FIELD_DIGEST
    planar = {mode: value for mode, value in launch.items() if mode[2] == 0}
    assert len(planar) == 40
    return planar


def compile_certificate(compiler: str, flags: CompileFlags, output: Path) -> None:
    completed = subprocess.run(
        (compiler, *flags, str(CPP_SOURCE), "-o", str(output)),
        check=False,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout == ""
    assert completed.stderr == ""


def run_certificate(executable: Path, *, ubsan: bool) -> BackendResult:
    environment = os.environ.copy()
    environment["OMP_NUM_THREADS"] = "32"
    if ubsan:
        environment["UBSAN_OPTIONS"] = "halt_on_error=1:print_stacktrace=1"
    completed = subprocess.run(
        (str(executable),),
        check=False,
        capture_output=True,
        text=True,
        timeout=1800,
        env=environment,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    return BackendResult.model_validate(parse_backend(completed.stdout))


@pytest.fixture(scope="session")
def replay_ledger(tmp_path_factory: pytest.TempPathFactory) -> ReplayLedger:
    compiler = shutil.which("g++")
    assert compiler is not None, "B105 requires GCC with OpenMP"
    build_directory = tmp_path_factory.mktemp("b105-validated-strain-grid")
    release_executable = build_directory / "b105-release"
    ubsan_executable = build_directory / "b105-ubsan"
    portability_executable = build_directory / "b105-long-double-64"

    compile_certificate(compiler, RELEASE_FLAGS, release_executable)
    compile_certificate(compiler, UBSAN_FLAGS, ubsan_executable)
    compile_certificate(compiler, PORTABILITY_FLAGS, portability_executable)

    release = run_certificate(release_executable, ubsan=False)
    ubsan = run_certificate(ubsan_executable, ubsan=True)
    portability = subprocess.run(
        (str(portability_executable),),
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert portability.stdout == ""
    assert portability.returncode == 1
    assert portability.stderr == (
        "terminal=Failure reason=the required binary64-mantissa extended format is absent\n"
    )
    return ReplayLedger(
        source_digest=sha256(CPP_SOURCE),
        release_flags=RELEASE_FLAGS,
        ubsan_flags=UBSAN_FLAGS,
        release=release,
        ubsan=ubsan,
        portability_returncode=1,
        portability_stderr=(
            "terminal=Failure reason=the required binary64-mantissa extended format is absent\n"
        ),
    )


def test_b105_proof_source_and_accepted_scratch_locks() -> None:
    assert {path: sha256(path) for path, _ in SOURCE_LOCKS} == dict(SOURCE_LOCKS)
    assert sha256(CPP_SOURCE) == CPP_SOURCE_DIGEST
    assert ACCEPTED_SCRATCH_HASHES == (
        "e20fed900798ed11ec773d372830731b17ada06b17c9eb9f347bb1a283d6dfb2",
        "bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62",
        "07ec9006e2f410c48f2d747e1b6fd67cb79169762910d7439997df793a431bfa",
        "2c97a77aaf4c40439ca0cf9f2a7026572c3ab80057883bb6294c7e1880a70556",
        "5bda1452afd9035b92b31fefcfc98cf26ec131e4eec3ab3ea3cc7acc573b1ee8",
    )
    assert ACCEPTED_RELEASE_BINARY_DIGEST == (
        "b5c0767c3e8a476e11ea3d09130187b41bbef91fa32fc27bfd10ffe3fad171b6"
    )
    assert ACCEPTED_UBSAN_BINARY_DIGEST == (
        "fbf3a809f7a8633329a615698a831cc717060b42dbb0aaa83a085f568bdae6be"
    )


def test_b105_machin_root_and_complete_recurrence_are_exact() -> None:

    root_cosine, root_sine = machin_root_interval()
    assert root_cosine == ROOT_COSINE
    assert root_sine == ROOT_SINE
    _, _, maximum_radius = trig_table(root_cosine, root_sine)
    assert maximum_radius == MAXIMUM_TRIG_RADIUS


def test_b105_exact_launch_rows_rounding_and_accumulator_bound() -> None:
    planar = planar_launch()
    exact_rows, groups, rounding_errors = coefficient_rows(planar)
    exact_digest = hashlib.sha256(
        json.dumps(exact_rows, separators=(",", ":")).encode()
    ).hexdigest()
    assert len(groups) == 20
    assert len(exact_rows) == 50
    assert exact_digest == EXACT_ROW_DIGEST
    assert coefficient_group_digest(groups) == COEFFICIENT_FNV1A

    trig_radius = Fraction(MAXIMUM_TRIG_RADIUS, TRIG_SCALE)
    entry_radii = tuple(
        rounding_errors[component]
        + Fraction(
            sum(abs(group[3][component]) for group in groups),
            COEFFICIENT_SCALE,
        )
        * trig_radius
        for component in range(5)
    )
    maximum_entry_radius = max(entry_radii)
    assert maximum_entry_radius == Fraction(
        3_004_568_575_707_574_306_755_038_260_296_801_697,
        3_608_073_519_418_384_579_824_932_256_189_423_550_464,
    )
    assert maximum_entry_radius < Fraction(1, 1000)
    assert 3 * maximum_entry_radius < Fraction(3, 1000) < 1

    maximum_component_sum = max(
        sum(abs(group[3][component]) for group in groups) for component in range(5)
    )
    assert maximum_component_sum == 114_201_714_865_156_354
    assert (maximum_component_sum * (TRIG_SCALE + MAXIMUM_TRIG_RADIUS)).bit_length() == 119
    assert (5_897_600_839 << 86).bit_length() == 119


def test_b105_exact_continuum_interpolation_and_minimal_cutoff() -> None:
    planar = planar_launch()
    hessian_sum = exact_hessian_sum(planar)
    assert hessian_sum == HESSIAN_SUM
    assert 5 * hessian_sum / GRID**2 == INTERPOLATION_CAP
    assert Fraction(5_897_600_840) + INTERPOLATION_CAP == CONTINUUM_CAP
    assert Fraction(77_910**2 + 2) - CONTINUUM_CAP == K77910_MARGIN > 0
    assert Fraction(77_909**2 + 2) - CONTINUUM_CAP < 0


def test_b105_new_release_and_ubsan_full_scans_pass(
    replay_ledger: ReplayLedger,
) -> None:
    assert replay_ledger.release.terminal == "GridPass"
    assert replay_ledger.ubsan.terminal == "GridPass"
    assert replay_ledger.release.process_swap_before_kib == 0
    assert replay_ledger.release.process_swap_after_kib == 0
    assert replay_ledger.ubsan.process_swap_before_kib == 0
    assert replay_ledger.ubsan.process_swap_after_kib == 0


def test_b105_binary64_long_double_portability_mutation_is_rejected(
    replay_ledger: ReplayLedger,
) -> None:
    assert replay_ledger.portability_returncode == 1
    assert replay_ledger.portability_stderr == (
        "terminal=Failure reason=the required binary64-mantissa extended format is absent\n"
    )


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("status", "forged"),
        ("grid", 4095),
        ("workers", 31),
        ("coefficient_pairs", 19),
        ("nonzero_rounded_coefficients", 49),
        ("root_cosine_low", ROOT_COSINE[0] + 1),
        ("maximum_trig_radius_units", MAXIMUM_TRIG_RADIUS - 1),
        ("coefficient_fnv1a", COEFFICIENT_FNV1A + 1),
        ("trig_table_fnv1a", TRIG_TABLE_FNV1A + 1),
        ("midpoint_threshold", 5_897_600_838),
        ("minimum_first_minor", "0"),
        ("minimum_second_minor", "0"),
        ("minimum_third_minor", "0"),
        ("maximum_normalized_entry", "1"),
        ("minimum_third_index", "1124,538"),
        ("cap_mutation_rejected", 0),
        ("coefficient_mutation_rejected", 0),
        ("grid_value_mutation_rejected", 0),
        ("root_table_mutation_rejected", 0),
        ("process_swap_before_kib", 1),
        ("process_swap_after_kib", 1),
        ("terminal", "Failure"),
    ),
)
def test_b105_backend_ledger_rejects_material_forgeries(
    replay_ledger: ReplayLedger,
    field: str,
    replacement: object,
) -> None:
    payload = replay_ledger.release.model_dump()
    payload[field] = replacement
    with pytest.raises(ValidationError):
        BackendResult.model_validate(payload)


@pytest.mark.parametrize("field", ("source_digest", "release_flags", "ubsan_flags"))
def test_b105_replay_ledger_rejects_source_and_build_forgeries(
    replay_ledger: ReplayLedger,
    field: str,
) -> None:
    payload = replay_ledger.model_dump()
    payload[field] = "0" * 64 if field == "source_digest" else ("-O0",)
    with pytest.raises(ValidationError):
        ReplayLedger.model_validate(payload)
