from __future__ import annotations

import hashlib
import json
import resource
import signal
import subprocess
import sys
import time
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError, model_validator

type Rational = Fraction
type Interval = tuple[Rational, Rational]
type Mode = tuple[int, int, int]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b113-exact-tail-wavepacket-growth.md"

SCHEMA_VERSION: Literal["b113-exact-tail-wavepacket-v1"] = "b113-exact-tail-wavepacket-v1"
WITNESS_TIME = Fraction(1, 168_575_810)
PHASE_POINT = (3_838, 1_104, 14)
HORIZONTAL_RADIUS = 768
VERTICAL_RADIUS = 1
VERTICAL_CUTOFF = 100_000
HORIZONTAL_CUTOFF = 77_910
V1 = 58_240_399
V2 = 664_117_652
POSITIVE_MODE_COUNT = 7_087_107
REAL_MODE_COUNT = 14_174_214
HORIZONTAL_CORNER_SQUARED = 2_591_686_656
HORIZONTAL_CUTOFF_SQUARED = 6_069_968_100
ROBUST_GATE = 3_000_000_000
TOLERANCE = Fraction(1, 2**220)
ADDRESS_SPACE_CAP = 24 * 1024**3
WALL_CAP_SECONDS = 1_800

EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_RATE_GROUP_DIGEST: Digest = (
    "fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"
)
EXPECTED_ENERGY_DIGEST: Digest = "0bdc5d6f6ed688ca3d3d0871b4dd8d03d721d76a03d98caae952f326dec72b75"
EXPECTED_DISSIPATION_DIGEST: Digest = (
    "4cde146a740f5b144e88e7d1c7b49c3f2d9c44947b3f8bb65908a6d604f5b36c"
)
EXPECTED_STRETCHING_LOWER_DIGEST: Digest = (
    "fa52f64730aab36e5b7b411554d1314da9e08f0bb9021763541e97d3332d07cc"
)
EXPECTED_STRETCHING_UPPER_DIGEST: Digest = (
    "2e9c06f84af28672bec6b69ec20f2e8f517ed6bae3fa7790e1f45a0df131d3c9"
)
EXPECTED_GENERATOR_LOWER_DIGEST: Digest = (
    "8eecc6e809a906bf91b10a80ea4cdef34ad918f0ea0f0f622f5e2bf6ccdab665"
)
EXPECTED_GENERATOR_UPPER_DIGEST: Digest = (
    "76d53308bca19a5ece96770db619097ce7154d51554b262b5a2471d85e5037f8"
)
SOURCE_LOCKS: tuple[tuple[Path, Digest], ...] = (
    (PROOF_PATH, "b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde"),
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
    (
        REPOSITORY_ROOT / "proofs/b92-decreasing-radius-first-slab.md",
        "910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e",
    ),
    (
        TEST_ROOT / "test_b92_decreasing_radius_first_slab.py",
        "47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195",
    ),
    (
        REPOSITORY_ROOT / "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        TEST_ROOT / "test_b95_lattice_shear_wiener_basin.py",
        "7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04",
    ),
    (
        REPOSITORY_ROOT / "research/b95-final-certificate-review.md",
        "014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8",
    ),
    (
        REPOSITORY_ROOT / "proofs/b96-first-picard-entry-frontier.md",
        "c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4",
    ),
    (
        TEST_ROOT / "test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        REPOSITORY_ROOT / "research/b96-final-certificate-review.md",
        "d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a",
    ),
    (
        REPOSITORY_ROOT / "research/b111-vertical-boundary-flux-route.md",
        "beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf",
    ),
    (
        REPOSITORY_ROOT / "research/b111-vertical-boundary-flux-review.md",
        "9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "this is one finite first-Picard-center linear tail form",
    "positive instantaneous linearized energy growth is not nonlinear growth",
    "the center is not the Navier-Stokes trajectory",
    "no tail closure, B95 entry, continuation, arbitrary-data, or Clay result follows",
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ResourceLedger(FrozenModel):
    wall_nanoseconds: PositiveInteger
    maximum_rss_kib: Annotated[int, Field(gt=0, lt=24 * 1024 * 1024)]
    process_swap_before_kib: Literal[0]
    process_swap_after_kib: Literal[0]


class CertificateSuccess(FrozenModel):
    schema_version: Literal["b113-exact-tail-wavepacket-v1"]
    status: Literal["ExactPositiveTailForm"]
    source_lock_digest: Literal["412850c05cd875db536c70988cf397e3ee3780182f8c3a4ca6c1cbb7f32871b6"]
    launch_digest: Literal["090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"]
    rate_group_digest: Literal["fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"]
    launch_count: Literal[44]
    rate_group_count: Literal[630]
    center_mode_count: Literal[658]
    center_vertical_grades: tuple[int, ...]
    horizontal_radius: Literal[768]
    vertical_radius: Literal[1]
    vertical_cutoff: Literal[100_000]
    horizontal_cutoff: Literal[77_910]
    positive_mode_count: Literal[7_087_107]
    real_mode_count: Literal[14_174_214]
    horizontal_corner_squared: Literal[2_591_686_656]
    horizontal_cutoff_squared: Literal[6_069_968_100]
    energy_digest: Literal["0bdc5d6f6ed688ca3d3d0871b4dd8d03d721d76a03d98caae952f326dec72b75"]
    dissipation_digest: Literal["4cde146a740f5b144e88e7d1c7b49c3f2d9c44947b3f8bb65908a6d604f5b36c"]
    stretching_lower_digest: Literal[
        "fa52f64730aab36e5b7b411554d1314da9e08f0bb9021763541e97d3332d07cc"
    ]
    stretching_upper_digest: Literal[
        "2e9c06f84af28672bec6b69ec20f2e8f517ed6bae3fa7790e1f45a0df131d3c9"
    ]
    generator_lower_digest: Literal[
        "8eecc6e809a906bf91b10a80ea4cdef34ad918f0ea0f0f622f5e2bf6ccdab665"
    ]
    generator_upper_digest: Literal[
        "76d53308bca19a5ece96770db619097ce7154d51554b262b5a2471d85e5037f8"
    ]
    stretching_lower_floor: Literal[14_509_530_893]
    stretching_upper_ceiling: Literal[14_509_530_894]
    dissipation_floor: Literal[10_879_764_632]
    dissipation_ceiling: Literal[10_879_764_633]
    generator_lower_floor: Literal[3_629_766_261]
    generator_upper_ceiling: Literal[3_629_766_262]
    robust_gate: Literal[3_000_000_000]
    excess_lower_floor: Literal[629_766_261]
    exact_comparison_digest: Literal[
        "0ba82bd6828d413b0cd255fa4b83b832769ac9492e464a618cfc8ef8453c2a28"
    ]
    mathematical_digest: Literal["955a5d9e29006ca75abcc70932dd735ac20bb6b6f4ecb4edbad71f139ae842b7"]
    resources: ResourceLedger
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def closes_only_the_exact_robust_gate(self) -> Self:
        if self.schema_version != SCHEMA_VERSION or self.nonclaims != NONCLAIMS:
            raise ValueError("the B113 schema or truth boundary drifted")
        if not (
            self.center_vertical_grades == (-2, -1, 0, 1, 2)
            and self.horizontal_corner_squared < self.horizontal_cutoff_squared
            and self.generator_lower_floor > self.robust_gate
            and self.excess_lower_floor == self.generator_lower_floor - self.robust_gate
        ):
            raise ValueError("the B113 support or robust exact gate failed")
        return self


class CertificateFailure(FrozenModel):
    schema_version: Literal["b113-exact-tail-wavepacket-v1"]
    status: Literal["ExactTailWavepacketFailure"]
    reason: NonemptyText
    resources: ResourceLedger | None


type CertificateOutcome = Annotated[
    CertificateSuccess | CertificateFailure, Field(discriminator="status")
]
OUTCOME_ADAPTER: TypeAdapter[CertificateOutcome] = TypeAdapter(CertificateOutcome)


def sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


def canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def verify_source_locks() -> Digest:
    rows: list[tuple[str, Digest]] = []
    for path, expected in SOURCE_LOCKS:
        actual = sha256(path)
        if actual != expected:
            raise ValueError(f"source lock drifted: {path.relative_to(REPOSITORY_ROOT)}")
        rows.append((str(path.relative_to(REPOSITORY_ROOT)), actual))
    return canonical_digest(rows)


def interval(value: Rational) -> Interval:
    return value, value


def add(left: Interval, right: Interval) -> Interval:
    return left[0] + right[0], left[1] + right[1]


def subtract(left: Interval, right: Interval) -> Interval:
    return left[0] - right[1], left[1] - right[0]


def multiply(left: Interval, right: Interval) -> Interval:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products), max(products)


def scale(value: Interval, scalar: Rational) -> Interval:
    if scalar >= 0:
        return scalar * value[0], scalar * value[1]
    return scalar * value[1], scalar * value[0]


def negate(value: Interval) -> Interval:
    return -value[1], -value[0]


def exp_negative_base(value: Rational) -> Interval:
    if not Fraction(0) <= value <= Fraction(1, 16):
        raise ValueError("the exponential base escaped range reduction")
    partial = Fraction(1)
    term = Fraction(1)
    lower = Fraction(0)
    upper = Fraction(1)
    for index in range(1, 10_000):
        term *= value / index
        partial = partial - term if index % 2 else partial + term
        if index % 2:
            lower = partial
        else:
            upper = partial
            if term < TOLERANCE:
                if not lower <= upper:
                    raise ValueError("the exponential interval inverted")
                return lower, upper
    raise RuntimeError("the exponential Taylor interval did not terminate")


@cache
def exp_negative(value: Rational) -> Interval:
    if value < 0:
        raise ValueError("the exponential magnitude became negative")
    halvings = 0
    reduced = value
    while reduced > Fraction(1, 16):
        reduced /= 2
        halvings += 1
    result = exp_negative_base(reduced)
    for _ in range(halvings):
        result = multiply(result, result)
    return result


def atan_bounds(reciprocal: int) -> Interval:
    value = Fraction(1, reciprocal)
    square = value * value
    partial = Fraction(0)
    power = value
    lower = Fraction(0)
    upper = value
    for index in range(10_000):
        term = power / (2 * index + 1)
        partial = partial + term if index % 2 == 0 else partial - term
        if index % 2:
            lower = partial
        else:
            upper = partial
            if index > 0 and term < TOLERANCE:
                return lower, upper
        power *= square
    raise RuntimeError("the Machin arctangent interval did not terminate")


@cache
def pi_bounds() -> Interval:
    atan_five = atan_bounds(5)
    atan_239 = atan_bounds(239)
    return (
        16 * atan_five[0] - 4 * atan_239[1],
        16 * atan_five[1] - 4 * atan_239[0],
    )


def sine_scalar_bounds(value: Rational) -> Interval:
    partial = value
    term = value
    square = value * value
    lower = value - value**3 / 6
    upper = value
    for index in range(1, 10_000):
        term *= square / ((2 * index) * (2 * index + 1))
        partial = partial - term if index % 2 else partial + term
        if index % 2:
            lower = partial
        else:
            upper = partial
            if term < TOLERANCE:
                return lower, upper
    raise RuntimeError("the sine interval did not terminate")


def cosine_scalar_bounds(value: Rational) -> Interval:
    partial = Fraction(1)
    term = Fraction(1)
    square = value * value
    lower = Fraction(0)
    upper = Fraction(1)
    for index in range(1, 10_000):
        term *= square / ((2 * index - 1) * (2 * index))
        partial = partial - term if index % 2 else partial + term
        if index % 2:
            lower = partial
        else:
            upper = partial
            if term < TOLERANCE:
                return lower, upper
    raise RuntimeError("the cosine interval did not terminate")


@cache
def first_octant_trig(step: int) -> tuple[Interval, Interval]:
    if not 0 <= step <= 512:
        raise ValueError("the phase step escaped the first octant")
    pi_interval = pi_bounds()
    angle_low = pi_interval[0] * step / 2_048
    angle_high = pi_interval[1] * step / 2_048
    sine = sine_scalar_bounds(angle_low)[0], sine_scalar_bounds(angle_high)[1]
    cosine = cosine_scalar_bounds(angle_high)[0], cosine_scalar_bounds(angle_low)[1]
    return cosine, sine


@cache
def phase_trig(phase: int) -> tuple[Interval, Interval]:
    normalized = phase % 4_096
    octant, offset = divmod(normalized, 512)
    reflected = 512 - offset
    if octant == 0:
        cosine, sine = first_octant_trig(offset)
    elif octant == 1:
        base_cosine, base_sine = first_octant_trig(reflected)
        cosine, sine = base_sine, base_cosine
    elif octant == 2:
        base_cosine, base_sine = first_octant_trig(offset)
        cosine, sine = negate(base_sine), base_cosine
    elif octant == 3:
        base_cosine, base_sine = first_octant_trig(reflected)
        cosine, sine = negate(base_cosine), base_sine
    elif octant == 4:
        base_cosine, base_sine = first_octant_trig(offset)
        cosine, sine = negate(base_cosine), negate(base_sine)
    elif octant == 5:
        base_cosine, base_sine = first_octant_trig(reflected)
        cosine, sine = negate(base_sine), negate(base_cosine)
    elif octant == 6:
        base_cosine, base_sine = first_octant_trig(offset)
        cosine, sine = base_sine, negate(base_cosine)
    else:
        base_cosine, base_sine = first_octant_trig(reflected)
        cosine, sine = base_cosine, negate(base_sine)
    return cosine, sine


def transformed(mode: Mode) -> tuple[int, int, int]:
    first = -46 * mode[0] + 9 * mode[1]
    second = 9 * mode[0] + 46 * mode[1]
    if first % 2_197 or second % 2_197:
        raise ValueError("a center mode escaped the invariant lattice")
    return first // 2_197, second // 2_197, mode[2]


def transformed_phase(mode: Mode) -> int:
    first, second, vertical = transformed(mode)
    return (
        first * PHASE_POINT[0] + second * PHASE_POINT[1] + vertical * PHASE_POINT[2] * 64
    ) % 4_096


def phase_imaginary(coefficient: tuple[Rational, Rational], phase: int) -> Interval:
    cosine, sine = phase_trig(phase)
    return add(scale(sine, coefficient[0]), scale(cosine, coefficient[1]))


def duhamel_factor(output_rate: int, input_rate: int) -> Interval:
    if output_rate == input_rate:
        return scale(exp_negative(WITNESS_TIME * output_rate), WITNESS_TIME)
    numerator = subtract(
        exp_negative(WITNESS_TIME * input_rate),
        exp_negative(WITNESS_TIME * output_rate),
    )
    return scale(numerator, Fraction(1, output_rate - input_rate))


def integer_sum(lower: int, upper: int) -> int:
    if lower > upper:
        return 0
    return (upper - lower + 1) * (lower + upper) // 2


def nonnegative_square_sum(upper: int) -> int:
    return upper * (upper + 1) * (2 * upper + 1) // 6


def integer_square_sum(lower: int, upper: int) -> int:
    if lower > upper:
        return 0
    if lower >= 0:
        return nonnegative_square_sum(upper) - nonnegative_square_sum(lower - 1)
    if upper <= 0:
        return nonnegative_square_sum(-lower) - nonnegative_square_sum(-upper - 1)
    return nonnegative_square_sum(-lower) + nonnegative_square_sum(upper)


def symmetric_fourth_sum(radius: int) -> int:
    return radius * (radius + 1) * (2 * radius + 1) * (3 * radius * radius + 3 * radius - 1) // 15


def intersection_moments(radius: int, shift: int) -> tuple[int, int, int]:
    lower = max(-radius, -radius - shift)
    upper = min(radius, radius - shift)
    if lower > upper:
        return 0, 0, 0
    return (
        upper - lower + 1,
        integer_sum(lower, upper),
        integer_square_sum(lower, upper),
    )


def energy_and_dissipation() -> tuple[Rational, Rational]:
    radius = HORIZONTAL_RADIUS
    horizontal_count = 2 * radius + 1
    square_sum = 2 * nonnegative_square_sum(radius)
    fourth_sum = symmetric_fourth_sum(radius)
    alpha = -46 * V1 + 9 * V2
    beta = 9 * V1 + 46 * V2
    horizontal_vector_square = V1 * V1 + V2 * V2
    projected_linear_square = horizontal_count * square_sum * (alpha * alpha + beta * beta)
    weighted_projected_square = (alpha * alpha + beta * beta) * (
        horizontal_count * fourth_sum + square_sum * square_sum
    )
    energy = Fraction(0)
    dissipation = Fraction(0)
    vertical_center = VERTICAL_CUTOFF + 1 + VERTICAL_RADIUS
    for offset in range(-VERTICAL_RADIUS, VERTICAL_RADIUS + 1):
        vertical_mode = vertical_center + offset
        energy += horizontal_count * horizontal_count * horizontal_vector_square + Fraction(
            projected_linear_square, vertical_mode * vertical_mode
        )
        dissipation += horizontal_vector_square * (
            2_197 * 2 * horizontal_count * square_sum
            + vertical_mode * vertical_mode * horizontal_count * horizontal_count
        )
        dissipation += (
            Fraction(2_197 * weighted_projected_square, vertical_mode * vertical_mode)
            + projected_linear_square
        )
    return energy, dissipation


def wavepacket_weight(mode: Mode) -> tuple[Rational, Rational, Rational]:
    first, second, vertical_shift = transformed(mode)
    a_count, a_sum, a_square = intersection_moments(HORIZONTAL_RADIUS, first)
    b_count, b_sum, b_square = intersection_moments(HORIZONTAL_RADIUS, second)
    if not a_count or not b_count:
        return Fraction(0), Fraction(0), Fraction(0)
    alpha = -46 * V1 + 9 * V2
    beta = 9 * V1 + 46 * V2
    count = a_count * b_count
    projected_sum = alpha * a_sum * b_count + beta * b_sum * a_count
    projected_square_sum = (
        alpha * alpha * a_square * b_count
        + 2 * alpha * beta * a_sum * b_sum
        + beta * beta * b_square * a_count
    )
    horizontal_dot = alpha * first + beta * second
    accumulated = [Fraction(0), Fraction(0), Fraction(0)]
    vertical_center = VERTICAL_CUTOFF + 1 + VERTICAL_RADIUS
    for offset in range(-VERTICAL_RADIUS, VERTICAL_RADIUS + 1):
        vertical_mode = vertical_center + offset
        output_vertical = vertical_mode + vertical_shift
        if not (
            vertical_center - VERTICAL_RADIUS
            <= output_vertical
            <= vertical_center + VERTICAL_RADIUS
        ):
            continue
        sum_x = horizontal_dot * count - Fraction(vertical_shift * projected_sum, vertical_mode)
        accumulated[0] += V1 * sum_x
        accumulated[1] += V2 * sum_x
        accumulated[2] -= Fraction(
            horizontal_dot * (projected_sum + horizontal_dot * count),
            output_vertical,
        ) - Fraction(
            vertical_shift * (projected_square_sum + horizontal_dot * projected_sum),
            vertical_mode * output_vertical,
        )
    return accumulated[0], accumulated[1], accumulated[2]


def weighted_spatial_imaginary(
    value: tuple[tuple[Fraction, Fraction], ...],
    mode: Mode,
    weight: tuple[Rational, Rational, Rational],
) -> Interval:
    total = interval(Fraction(0))
    mode_phase = transformed_phase(mode)
    for component, scalar in zip(value, weight, strict=True):
        total = add(total, scale(phase_imaginary(component, mode_phase), scalar))
    return total


def process_swap_kib() -> int:
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmSwap:"):
            return int(line.split()[1])
    raise RuntimeError("VmSwap is absent from /proc/self/status")


def maximum_rss_kib() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def floor_fraction(value: Rational) -> int:
    return value.numerator // value.denominator


def ceiling_fraction(value: Rational) -> int:
    return -((-value.numerator) // value.denominator)


def build_certificate() -> CertificateSuccess:
    started = time.monotonic_ns()
    swap_before = process_swap_kib()
    if swap_before:
        raise RuntimeError("the certificate process had nonzero swap before reconstruction")
    source_lock_digest = verify_source_locks()
    sys.path.insert(0, str(TEST_ROOT))
    import test_b96_first_picard_entry_frontier as b96
    import test_finite_support_clean_edge_obstruction as exact

    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    launch_digest = b96._field_digest(launch)
    rate_group_digest = b96._rate_group_digest(groups)
    if launch_digest != EXPECTED_LAUNCH_DIGEST or rate_group_digest != EXPECTED_RATE_GROUP_DIGEST:
        raise ValueError("the B96 launch or rate-group digest drifted")
    center_modes = set(launch) | {mode for mode, _ in groups}
    center_vertical_grades = tuple(sorted({mode[2] for mode in center_modes}))
    if len(center_modes) != 658 or center_vertical_grades != (-2, -1, 0, 1, 2):
        raise ValueError("the exact center support drifted")

    stretching = interval(Fraction(0))
    for mode, value in sorted(launch.items()):
        spatial = weighted_spatial_imaginary(value, mode, wavepacket_weight(mode))
        factor = exp_negative(WITNESS_TIME * exact._mode_squared(mode))
        stretching = add(stretching, multiply(spatial, factor))
    for (mode, input_rate), value in sorted(groups.items()):
        spatial = weighted_spatial_imaginary(value, mode, wavepacket_weight(mode))
        factor = duhamel_factor(exact._mode_squared(mode), input_rate)
        stretching = add(stretching, multiply(spatial, factor))

    energy, dissipation = energy_and_dissipation()
    stretching_quotient = scale(stretching, Fraction(1, energy))
    dissipation_quotient = Fraction(dissipation, energy)
    generator = subtract(stretching_quotient, interval(dissipation_quotient))
    excess = subtract(generator, interval(Fraction(ROBUST_GATE)))
    if excess[0] <= 0:
        raise ValueError("the exact three-billion robust gate failed")

    exact_rows = (
        energy,
        dissipation,
        stretching[0],
        stretching[1],
        generator[0],
        generator[1],
        excess[0],
    )
    exact_comparison_digest = canonical_digest(
        tuple(f"{value.numerator}/{value.denominator}" for value in exact_rows)
    )
    deterministic_payload = {
        "source_lock_digest": source_lock_digest,
        "launch_digest": launch_digest,
        "rate_group_digest": rate_group_digest,
        "energy_digest": fraction_digest(energy),
        "dissipation_digest": fraction_digest(dissipation),
        "stretching_lower_digest": fraction_digest(stretching[0]),
        "stretching_upper_digest": fraction_digest(stretching[1]),
        "generator_lower_digest": fraction_digest(generator[0]),
        "generator_upper_digest": fraction_digest(generator[1]),
        "exact_comparison_digest": exact_comparison_digest,
        "generator_lower_floor": floor_fraction(generator[0]),
        "excess_lower_floor": floor_fraction(excess[0]),
        "nonclaims": NONCLAIMS,
    }
    swap_after = process_swap_kib()
    if swap_after:
        raise RuntimeError("the certificate process used swap")
    return CertificateSuccess.model_validate(
        {
            "schema_version": SCHEMA_VERSION,
            "status": "ExactPositiveTailForm",
            "source_lock_digest": source_lock_digest,
            "launch_digest": launch_digest,
            "rate_group_digest": rate_group_digest,
            "launch_count": len(launch),
            "rate_group_count": len(groups),
            "center_mode_count": len(center_modes),
            "center_vertical_grades": center_vertical_grades,
            "horizontal_radius": HORIZONTAL_RADIUS,
            "vertical_radius": VERTICAL_RADIUS,
            "vertical_cutoff": VERTICAL_CUTOFF,
            "horizontal_cutoff": HORIZONTAL_CUTOFF,
            "positive_mode_count": POSITIVE_MODE_COUNT,
            "real_mode_count": REAL_MODE_COUNT,
            "horizontal_corner_squared": HORIZONTAL_CORNER_SQUARED,
            "horizontal_cutoff_squared": HORIZONTAL_CUTOFF_SQUARED,
            "energy_digest": fraction_digest(energy),
            "dissipation_digest": fraction_digest(dissipation),
            "stretching_lower_digest": fraction_digest(stretching[0]),
            "stretching_upper_digest": fraction_digest(stretching[1]),
            "generator_lower_digest": fraction_digest(generator[0]),
            "generator_upper_digest": fraction_digest(generator[1]),
            "stretching_lower_floor": floor_fraction(stretching_quotient[0]),
            "stretching_upper_ceiling": ceiling_fraction(stretching_quotient[1]),
            "dissipation_floor": floor_fraction(dissipation_quotient),
            "dissipation_ceiling": ceiling_fraction(dissipation_quotient),
            "generator_lower_floor": floor_fraction(generator[0]),
            "generator_upper_ceiling": ceiling_fraction(generator[1]),
            "robust_gate": ROBUST_GATE,
            "excess_lower_floor": floor_fraction(excess[0]),
            "exact_comparison_digest": exact_comparison_digest,
            "mathematical_digest": canonical_digest(deterministic_payload),
            "resources": ResourceLedger(
                wall_nanoseconds=time.monotonic_ns() - started,
                maximum_rss_kib=maximum_rss_kib(),
                process_swap_before_kib=swap_before,
                process_swap_after_kib=swap_after,
            ),
            "nonclaims": NONCLAIMS,
        }
    )


def install_resource_guards() -> None:
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    if hard != resource.RLIM_INFINITY and hard < ADDRESS_SPACE_CAP:
        raise RuntimeError("the hard address-space limit is below 24 GiB")
    if soft == resource.RLIM_INFINITY or soft > ADDRESS_SPACE_CAP:
        resource.setrlimit(resource.RLIMIT_AS, (ADDRESS_SPACE_CAP, hard))

    def alarm_handler(_signal_number: int, _frame: object) -> None:
        raise TimeoutError("the B113 certificate exceeded its wall cap")

    signal.signal(signal.SIGALRM, alarm_handler)
    signal.alarm(WALL_CAP_SECONDS)


def emit_certificate() -> int:
    resources: ResourceLedger | None = None
    try:
        install_resource_guards()
        result: CertificateOutcome = build_certificate()
        resources = result.resources
        return_code = 0
    except Exception as error:  # The CLI boundary serializes every fail-closed outcome.
        result = CertificateFailure(
            schema_version=SCHEMA_VERSION,
            status="ExactTailWavepacketFailure",
            reason=str(error),
            resources=resources,
        )
        return_code = 1
    finally:
        signal.alarm(0)
    sys.stdout.write(result.model_dump_json() + "\n")
    return return_code


@pytest.fixture(scope="session")
def certificate() -> CertificateSuccess:
    completed = subprocess.run(
        (sys.executable, str(Path(__file__).resolve()), "--certificate"),
        check=False,
        capture_output=True,
        text=True,
        timeout=WALL_CAP_SECONDS + 30,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert completed.stderr == ""
    outcome = OUTCOME_ADAPTER.validate_json(completed.stdout)
    assert isinstance(outcome, CertificateSuccess)
    return outcome


def test_b113_exact_certificate_closes_the_robust_gate(
    certificate: CertificateSuccess,
) -> None:
    assert certificate.status == "ExactPositiveTailForm"
    assert certificate.generator_lower_floor == 3_629_766_261
    assert certificate.excess_lower_floor == 629_766_261


def test_b113_wavepacket_support_is_strict() -> None:
    assert POSITIVE_MODE_COUNT == 3 * (2 * HORIZONTAL_RADIUS + 1) ** 2
    assert REAL_MODE_COUNT == 2 * POSITIVE_MODE_COUNT
    assert HORIZONTAL_CORNER_SQUARED == 2_197 * 2 * HORIZONTAL_RADIUS**2
    assert HORIZONTAL_CORNER_SQUARED < HORIZONTAL_CUTOFF_SQUARED
    assert VERTICAL_CUTOFF + 1 == 100_001


@pytest.mark.parametrize("radius", (1, 2, 3, 5))
@pytest.mark.parametrize("shift", (-7, -2, -1, 0, 1, 2, 7))
def test_b113_intersection_moments_match_direct_enumeration(radius: int, shift: int) -> None:
    retained = [value for value in range(-radius, radius + 1) if -radius <= value + shift <= radius]
    assert intersection_moments(radius, shift) == (
        len(retained),
        sum(retained),
        sum((value * value for value in retained), 0),
    )


def test_b113_outward_elementary_intervals_are_ordered() -> None:
    assert Fraction(333, 106) < pi_bounds()[0] < pi_bounds()[1] < Fraction(355, 113)
    for value in (Fraction(0), Fraction(1, 10), Fraction(31)):
        lower, upper = exp_negative(value)
        assert Fraction(0) < lower <= upper <= Fraction(1)
    for phase in range(4_096):
        cosine, sine = phase_trig(phase)
        assert cosine[0] <= cosine[1]
        assert sine[0] <= sine[1]


def test_b113_success_model_rejects_material_mutations(
    certificate: CertificateSuccess,
) -> None:
    payload = certificate.model_dump()
    mutations: tuple[tuple[str, object], ...] = (
        ("status", "ExactTailWavepacketFailure"),
        ("horizontal_radius", 769),
        ("vertical_cutoff", 99_999),
        ("real_mode_count", REAL_MODE_COUNT - 2),
        ("horizontal_corner_squared", HORIZONTAL_CUTOFF_SQUARED),
        ("energy_digest", "0" * 64),
        ("generator_lower_floor", ROBUST_GATE),
        ("excess_lower_floor", 0),
        ("nonclaims", ("overclaim",)),
    )
    for key, value in mutations:
        mutated = dict(payload)
        mutated[key] = value
        with pytest.raises(ValidationError):
            CertificateSuccess.model_validate(mutated)


def test_b113_failure_outcome_is_discriminated() -> None:
    failure = CertificateFailure(
        schema_version=SCHEMA_VERSION,
        status="ExactTailWavepacketFailure",
        reason="mutation probe",
        resources=None,
    )
    reconstructed = OUTCOME_ADAPTER.validate_python(failure.model_dump())
    assert isinstance(reconstructed, CertificateFailure)


if __name__ == "__main__":
    if sys.argv[1:] != ["--certificate"]:
        raise SystemExit("usage: test_b113_exact_tail_wavepacket_growth.py --certificate")
    raise SystemExit(emit_certificate())
