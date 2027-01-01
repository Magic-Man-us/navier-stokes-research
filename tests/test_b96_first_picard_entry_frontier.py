from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from collections.abc import Callable
from decimal import ROUND_CEILING, ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))

import b46_fixed_center_p6_generator as generator  # noqa: E402
import test_b56_attenuated_two_scale_launch as b56  # noqa: E402
import test_b92_decreasing_radius_first_slab as b92  # noqa: E402
import test_b95_lattice_shear_wiener_basin as b95  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402

type Rational = Fraction
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type ModelPayload = dict[str, object]
type Mode = exact.Mode
type ExactVector = exact.ExactVector
type ExactField = exact.ExactField
type HorizontalCoordinate = tuple[int, int]
type Word = tuple[int, ...]
type Atom = tuple[HorizontalCoordinate, Mode, ExactVector]
type AtomTable = tuple[Atom, ...]
type WordBucket = dict[HorizontalCoordinate, list[Word]]
type WordTables = dict[int, WordBucket]
type VectorText = tuple[tuple[str, str], tuple[str, str], tuple[str, str]]

PROOF_PATH = REPOSITORY_ROOT / "proofs/b96-first-picard-entry-frontier.md"
SOURCE_B56_PROOF_PATH = REPOSITORY_ROOT / "proofs/b56-attenuated-two-scale-launch.md"
SOURCE_B56_TEST_PATH = REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py"
SOURCE_EXACT_TEST_PATH = REPOSITORY_ROOT / "tests/test_finite_support_clean_edge_obstruction.py"
SOURCE_B92_PROOF_PATH = REPOSITORY_ROOT / "proofs/b92-decreasing-radius-first-slab.md"
SOURCE_B92_TEST_PATH = REPOSITORY_ROOT / "tests/test_b92_decreasing_radius_first_slab.py"
SOURCE_B95_PROOF_PATH = REPOSITORY_ROOT / "proofs/b95-lattice-shear-wiener-basin.md"
SOURCE_B95_TEST_PATH = REPOSITORY_ROOT / "tests/test_b95_lattice_shear_wiener_basin.py"
SOURCE_B95_REVIEW_PATH = REPOSITORY_ROOT / "research/b95-final-certificate-review.md"

PROOF_DIGEST: Digest = "c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4"
SOURCE_B56_PROOF_DIGEST: Digest = "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097"
SOURCE_B56_TEST_DIGEST: Digest = "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
SOURCE_EXACT_TEST_DIGEST: Digest = (
    "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346"
)
SOURCE_B92_PROOF_DIGEST: Digest = "910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e"
SOURCE_B92_TEST_DIGEST: Digest = "47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195"
SOURCE_B95_PROOF_DIGEST: Digest = "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e"
SOURCE_B95_TEST_DIGEST: Digest = "7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04"
SOURCE_B95_REVIEW_DIGEST: Digest = (
    "014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8"
)

SCHEMA_VERSION: Literal["b96-first-picard-entry-frontier-v1"] = "b96-first-picard-entry-frontier-v1"
LAUNCH_SUPPORT_COUNT = 44
LAUNCH_FIELD_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
RATE_GROUP_COUNT = 630
D1_MODE_COUNT = 622
CENTER_MODE_COUNT = 658
CENTER_NON_SHEAR_COUNT = 654
RATE_GROUP_DIGEST: Digest = "fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"

DECIMAL_PRECISION = 90
SQRT_DENOMINATOR = 10**12
NEAREST = Context(prec=DECIMAL_PRECISION, rounding=ROUND_HALF_EVEN)
UPWARD = Context(prec=DECIMAL_PRECISION, rounding=ROUND_CEILING)
EARLY_TIME = Fraction(3, 10_000_000)
TERMINAL_TIME = Fraction(1, 1_000_000)

EARLY_HEAT_A = Decimal(
    "2.44444331111307666466300115907454274363624519242794257002728508194387846905333829839777581"
)
EARLY_HEAT_D = Decimal(
    "2.88888722222606332933500231747408552777248835985597192576560141399623907770935525698223771"
)
EARLY_HEAT_R = Decimal(
    "0.872260646075207662256218414608129053416137547116796414529568743441282083972752662141766208"
)
EARLY_D1_R = Decimal(
    "1.46396494172730519910550537898566192059980853900518581569009415707810426697534279787328037"
)
EARLY_CENTER_R = Decimal(
    "2.33622558780251286136172379359379097401594608612198223021966290051938635094809546001504658"
)
EARLY_ENCLOSURE_DIGEST: Digest = "e3b9357d257bd9b0927e6c4bbc3bb618bc8fd49aaff2fa061e7d96a61ff2a701"
EARLY_A_CAP = Fraction(5, 2)
EARLY_D_CAP = Fraction(3)
EARLY_R_CAP = Fraction(12, 5)

TERMINAL_HEAT_A = Decimal(
    "2.44444066667277776648149874997959816727189886098840780436640905991707618839706882090402812"
)
TERMINAL_HEAT_D = Decimal(
    "2.88888333334455553329633074995921300120768661126252984484393474240855713874900375916549334"
)
TERMINAL_HEAT_R = Decimal(
    "1.84863291530930395105410981833275336770399423265382491314761081172550730546456919949838219E-15"
)
TERMINAL_D1_R = Decimal(
    "8.75821313275836015684926017406907043660081269097480168970159471165990756909607340008537784E-8"
)
TERMINAL_CENTER_R = Decimal(
    "8.75821331762165168777965527948005226987614946137422495508408602642098874164680394654229779E-8"
)
TERMINAL_ENCLOSURE_DIGEST: Digest = (
    "c7bf2a6e40d513bc24d940522969b9fc6972b4edf74eefd1dd82301082c9b9df"
)
TERMINAL_A_CAP = Fraction(22, 9)
TERMINAL_D_CAP = Fraction(26, 9)
TERMINAL_R_CAP = Fraction(1, 1_000_000)

ERROR_A_CAP = Fraction(3)
ERROR_D_CAP = Fraction(10)
ERROR_R_CAP = Fraction(3)
FULL_A_CAP = Fraction(49, 9)
FULL_D_CAP = Fraction(116, 9)
FULL_R_CAP = Fraction(3_000_001, 1_000_000)
B95_C = Fraction(1, 2)
B95_GATE_LEFT = Fraction(1_705_756_941_518_519_287, 1_743_319_500_000_000_000)
B95_GATE_MARGIN = Fraction(37_562_558_481_480_713, 1_743_319_500_000_000_000)
INVARIANT_HORIZONTAL_GAP = 2_197

PRIMITIVE_TARGETS: tuple[HorizontalCoordinate, ...] = (
    (0, 1),
    (0, -1),
    (1, 0),
    (-1, 0),
)
ACCESSIBLE_TARGETS: tuple[HorizontalCoordinate, HorizontalCoordinate] = ((0, 1), (0, -1))
MINIMUM_PRIMITIVE_WORD_LENGTH = 8
FIRST_PRIMITIVE_TAYLOR_ORDER = 7
MAXIMUM_HALF_WORD_LENGTH = 4
EXPECTED_REPRESENTATION_COUNTS = (
    (0, 0, 0, 0),
    (0, 0, 0, 0),
    (0, 0, 0, 0),
    (0, 0, 0, 0),
    (0, 0, 0, 0),
    (0, 0, 0, 0),
    (0, 0, 0, 0),
    (2, 2, 0, 0),
)
EXPECTED_RAW_HALF_PAIR_COUNTS = (52, 52, 0, 0)
EXPECTED_ATOM_TABLE_DIGEST: Digest = (
    "83387118ef43ac31bdf4dafabcdfd532451f879e261ee0e34c2a0c68b222d7fa"
)
EXPECTED_WORD_TABLE_DIGEST: Digest = (
    "d9c9e3d7e6ce9ff43e6fb683cf0011df06bb5b2b25184fd57ba7bb175c01083c"
)
EXPECTED_WITNESS_DIGEST: Digest = "75dec479cc1893162f390c1600e3a08bb8ea31c9fa164149b52dcb2d30436c20"
EXPECTED_DEGREE_TWO_DIGEST: Digest = (
    "a87ced869f67a8a8ed5b88204288b4bb1fe18b56196f996c47504518a5ec4018"
)
EXPECTED_C7_SHELL_DIGEST: Digest = (
    "92edd56dfd4265e1135873a141be0d2fae85caa3ce176240a4b6a0bc169f3be3"
)
EXPECTED_STRUCTURAL_DIGEST: Digest = (
    "011b13a98dbd0ee8e3096db9fd987cda5eede2ed7fef8aa68a49a7c0c5cf2fdc"
)
EXPECTED_MULTIISET_CACHE_MISSES = 1_210
EXPECTED_C7_COEFFICIENT = (
    ("0/1", "0/1"),
    ("0/1", "0/1"),
    (
        "321476872570076599394740969276685997102779781992311099682768462411894665163510921423723528250860355697980814400839116292008367817577073668521984000000000000000/6531483284869289513858244081439072597210028852996613264685010120630150062688576661674820630918203302791956574637179",
        "0/1",
    ),
)

NONCLAIMS = (
    "the finite first-Picard center is not the Navier-Stokes solution",
    "no full-tail endpoint error bound is supplied",
    "the B95 entry statement is conditional on the declared full-tail error box",
    "the primitive-shell calculation constructs no complete c5, c6, or c7 field",
    "formal Taylor coefficients are not trajectory bounds and have no certified remainder",
    "no first entry time or maximality statement is proved",
    "no arbitrary-data regularity theorem is proved",
    "no Clay Millennium problem solution is claimed",
)


def _digest(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _model_payload(model: BaseModel) -> ModelPayload:
    return {name: getattr(model, name) for name in type(model).model_fields}


def _fraction_text(value: Rational) -> str:
    return f"{value.numerator}/{value.denominator}"


def _vector_text(value: ExactVector) -> VectorText:
    return tuple(
        (_fraction_text(component[0]), _fraction_text(component[1])) for component in value
    )  # type: ignore[return-value]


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


def _launch() -> ExactField:
    return b56._composite(b56.AMPLITUDE)


def _active_rate_groups(launch: ExactField) -> dict[tuple[Mode, int], ExactVector]:
    curl = exact._field_curl(launch)
    groups: defaultdict[tuple[Mode, int], ExactVector] = defaultdict(lambda: exact.ZERO_VECTOR)
    for left_mode, left_value in launch.items():
        for right_mode, right_curl in curl.items():
            output_mode = exact._add_modes(left_mode, right_mode)
            projected = exact._project_mode(
                output_mode,
                exact._vector_cross(left_value, right_curl),
            )
            if projected == exact.ZERO_VECTOR:
                continue
            input_rate = exact._mode_squared(left_mode) + exact._mode_squared(right_mode)
            key = output_mode, input_rate
            groups[key] = exact._vector_add(groups[key], projected)
    return {key: value for key, value in groups.items() if value != exact.ZERO_VECTOR}


def _rate_group_digest(groups: dict[tuple[Mode, int], ExactVector]) -> Digest:
    rows: list[object] = []
    for (mode, rate), value in sorted(groups.items()):
        components = [
            [
                [component[0].numerator, component[0].denominator],
                [component[1].numerator, component[1].denominator],
            ]
            for component in value
        ]
        rows.append([list(mode), rate, components])
    return hashlib.sha256(
        json.dumps(rows, separators=(",", ":"), sort_keys=False).encode()
    ).hexdigest()


def _upward_sqrt(value: NonnegativeRational) -> NonnegativeRational:
    scaled = (value.numerator * SQRT_DENOMINATOR**2 + value.denominator - 1) // value.denominator
    numerator = math.isqrt(scaled)
    if numerator * numerator < scaled:
        numerator += 1
    result = Fraction(numerator, SQRT_DENOMINATOR)
    if result * result < value:
        raise ValueError("the rational square-root enclosure rounded downward")
    return result


def _decimal_fraction_up(value: Rational) -> Decimal:
    with localcontext(UPWARD):
        return Decimal(value.numerator) / Decimal(value.denominator)


def _decimal_fraction_exact(value: Rational) -> Decimal:
    with localcontext(NEAREST):
        result = Decimal(value.numerator) / Decimal(value.denominator)
    if Fraction(result) != value:
        raise ValueError("a required exact terminating decimal did not terminate")
    return result


def _exp_outward(negative_argument: Decimal) -> tuple[Decimal, Decimal]:
    if negative_argument > 0:
        raise ValueError("the exponential argument must be nonpositive")
    nearest = NEAREST.exp(negative_argument)
    return NEAREST.next_minus(nearest), NEAREST.next_plus(nearest)


def _multiply_up(left: Decimal, right: Decimal) -> Decimal:
    return UPWARD.multiply(left, right)


def _add_up(left: Decimal, right: Decimal) -> Decimal:
    return UPWARD.add(left, right)


def _coefficient_magnitude_up(value: ExactVector) -> Decimal:
    square = sum(
        (component[0] ** 2 + component[1] ** 2 for component in value),
        Fraction(0),
    )
    return _decimal_fraction_up(_upward_sqrt(square))


def _heat_adr_up(launch: ExactField, time: Rational) -> tuple[Decimal, Decimal, Decimal]:
    time_decimal = _decimal_fraction_exact(time)
    a_value = Decimal(0)
    d_value = Decimal(0)
    r_value = Decimal(0)
    for mode, value in launch.items():
        _, exponential_up = _exp_outward(-Decimal(exact._mode_squared(mode)) * time_decimal)
        term = _multiply_up(_coefficient_magnitude_up(value), exponential_up)
        if mode[:2] == (0, 0):
            a_value = _add_up(a_value, term)
            d_value = _add_up(d_value, _multiply_up(Decimal(abs(mode[2])), term))
        else:
            r_value = _add_up(r_value, term)
    return a_value, d_value, r_value


def _duhamel_factor_up(output_rate: int, input_rate: int, time: Rational) -> Decimal:
    time_decimal = _decimal_fraction_exact(time)
    if output_rate == input_rate:
        _, exponential_up = _exp_outward(-Decimal(output_rate) * time_decimal)
        return _multiply_up(time_decimal, exponential_up)
    lower_rate = min(output_rate, input_rate)
    upper_rate = max(output_rate, input_rate)
    _, slow_exponential_up = _exp_outward(-Decimal(lower_rate) * time_decimal)
    fast_exponential_down, _ = _exp_outward(-Decimal(upper_rate) * time_decimal)
    numerator_up = UPWARD.subtract(slow_exponential_up, fast_exponential_down)
    return UPWARD.divide(numerator_up, Decimal(upper_rate - lower_rate))


def _d1_r_up(groups: dict[tuple[Mode, int], ExactVector], time: Rational) -> Decimal:
    total = Decimal(0)
    for (mode, input_rate), value in groups.items():
        if mode[:2] == (0, 0):
            raise ValueError("the exact first Duhamel iterate acquired a shear row")
        factor = _duhamel_factor_up(exact._mode_squared(mode), input_rate, time)
        total = _add_up(total, _multiply_up(_coefficient_magnitude_up(value), factor))
    return total


class _CenterValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    time: PositiveRational
    heat_a_up: Decimal
    heat_d_up: Decimal
    heat_r_up: Decimal
    d1_r_up: Decimal
    center_r_up: Decimal
    enclosure_digest: Digest


@cache
def _center_values(time: Rational) -> _CenterValues:
    launch = _launch()
    groups = _active_rate_groups(launch)
    heat_a, heat_d, heat_r = _heat_adr_up(launch, time)
    d1_r = _d1_r_up(groups, time)
    center_r = _add_up(heat_r, d1_r)
    if time == EARLY_TIME:
        cap_text = "center_caps=5/2,3,12/5"
        error_text = "error_caps=1/2,1,8/5"
    elif time == TERMINAL_TIME:
        cap_text = "center_caps=22/9,26/9,1/1000000"
        error_text = "error_caps=3,10,3"
    else:
        raise ValueError("the center enclosure requested an unfrozen time")
    payload = "|".join(
        (
            f"t={time.numerator}/{time.denominator}",
            f"heat_A_up={heat_a}",
            f"heat_D_up={heat_d}",
            f"heat_R_up={heat_r}",
            f"D1_R_up={d1_r}",
            f"center_R_up={center_r}",
            cap_text,
            error_text,
        )
    )
    return _CenterValues(
        time=time,
        heat_a_up=heat_a,
        heat_d_up=heat_d,
        heat_r_up=heat_r,
        d1_r_up=d1_r,
        center_r_up=center_r,
        enclosure_digest=hashlib.sha256(payload.encode()).hexdigest(),
    )


def _transformed(mode: Mode) -> HorizontalCoordinate:
    x_value, y_value, _ = mode
    first_numerator = -46 * x_value + 9 * y_value
    second_numerator = 9 * x_value + 46 * y_value
    if first_numerator % INVARIANT_HORIZONTAL_GAP:
        raise ValueError("a launch mode escaped the first lattice coordinate")
    if second_numerator % INVARIANT_HORIZONTAL_GAP:
        raise ValueError("a launch mode escaped the second lattice coordinate")
    return (
        first_numerator // INVARIANT_HORIZONTAL_GAP,
        second_numerator // INVARIANT_HORIZONTAL_GAP,
    )


def _atoms() -> AtomTable:
    atoms = tuple(
        sorted(
            (
                (_transformed(mode), mode, value)
                for mode, value in _launch().items()
                if mode[:2] != (0, 0)
            ),
            key=lambda atom: (atom[0], atom[1]),
        )
    )
    if len(atoms) != 40 or len({atom[0] for atom in atoms}) != 40:
        raise ValueError("the exact non-shear launch atom count changed")
    if any(atom[1][2] != 0 for atom in atoms):
        raise ValueError("a non-shear launch atom acquired vertical wave number")
    return atoms


def _coordinate_sum(word: Word, atoms: AtomTable) -> HorizontalCoordinate:
    return (
        sum(atoms[index][0][0] for index in word),
        sum(atoms[index][0][1] for index in word),
    )


def _mode_sum(word: Word, atoms: AtomTable) -> Mode:
    return (
        sum(atoms[index][1][0] for index in word),
        sum(atoms[index][1][1] for index in word),
        sum(atoms[index][1][2] for index in word),
    )


def _word_tables(atoms: AtomTable) -> WordTables:
    tables: WordTables = {}
    for length in range(1, MAXIMUM_HALF_WORD_LENGTH + 1):
        bucket: WordBucket = defaultdict(list)
        for word in itertools.combinations_with_replacement(range(len(atoms)), length):
            bucket[_coordinate_sum(word, atoms)].append(word)
        tables[length] = dict(bucket)
    return tables


def _word_table_digest(tables: WordTables) -> Digest:
    digest = hashlib.sha256()
    for length in sorted(tables):
        for coordinate, words in sorted(tables[length].items()):
            digest.update(f"{length}:{coordinate[0]},{coordinate[1]}:".encode())
            for word in words:
                digest.update((",".join(map(str, word)) + ";").encode())
    return digest.hexdigest()


def _representations(
    target: HorizontalCoordinate,
    length: PositiveInteger,
    tables: WordTables,
) -> tuple[Word, ...]:
    if length <= MAXIMUM_HALF_WORD_LENGTH:
        return tuple(tables[length].get(target, ()))
    left_length = length // 2
    right_length = length - left_length
    result: set[Word] = set()
    for left_sum, left_words in tables[left_length].items():
        complement = target[0] - left_sum[0], target[1] - left_sum[1]
        for left_word in left_words:
            for right_word in tables[right_length].get(complement, ()):
                result.add(tuple(sorted((*left_word, *right_word))))
    return tuple(sorted(result))


def _raw_half_pair_count(target: HorizontalCoordinate, tables: WordTables) -> int:
    total = 0
    for left_sum, left_words in tables[4].items():
        complement = target[0] - left_sum[0], target[1] - left_sum[1]
        total += len(left_words) * len(tables[4].get(complement, ()))
    return total


def _determinant_gcd(atoms: AtomTable) -> Literal[1]:
    result = 0
    for left, right in itertools.combinations((atom[0] for atom in atoms), 2):
        result = math.gcd(result, abs(left[0] * right[1] - left[1] * right[0]))
    if result != 1:
        raise ValueError("the 40 transformed atoms do not generate the full lattice")
    return 1


def _bilinear_mode(
    left_mode: Mode,
    left_value: ExactVector,
    right_mode: Mode,
    right_value: ExactVector,
) -> ExactVector:
    right_curl = exact._vector_scale(
        exact._vector_cross(exact._mode_vector(right_mode), right_value),
        exact.IMAGINARY_UNIT,
    )
    return exact._project_mode(
        exact._add_modes(left_mode, right_mode),
        exact._vector_cross(left_value, right_curl),
    )


@cache
def _submultisets(word: Word) -> tuple[Word, ...]:
    counts = Counter(word)
    indices = tuple(sorted(counts))
    result: list[Word] = []
    for multiplicities in itertools.product(*(range(counts[index] + 1) for index in indices)):
        size = sum(multiplicities)
        if size in (0, len(word)):
            continue
        result.append(
            tuple(
                index
                for index, multiplicity in zip(indices, multiplicities, strict=True)
                for _ in range(multiplicity)
            )
        )
    return tuple(result)


def _complement(word: Word, subword: Word) -> Word:
    counts = Counter(word)
    counts.subtract(subword)
    if any(value < 0 for value in counts.values()):
        raise ValueError("the formal recurrence received a non-subword")
    return tuple(index for index in sorted(counts) for _ in range(counts[index]))


def _multiset_coefficient_factory(
    atoms: AtomTable,
) -> tuple[Callable[[Word], ExactVector], Callable[[], int]]:
    @cache
    def coefficient(word: Word) -> ExactVector:
        if len(word) == 1:
            return atoms[word[0]][2]
        result = exact.ZERO_VECTOR
        for left_word in _submultisets(word):
            right_word = _complement(word, left_word)
            result = exact._vector_add(
                result,
                _bilinear_mode(
                    _mode_sum(left_word, atoms),
                    coefficient(left_word),
                    _mode_sum(right_word, atoms),
                    coefficient(right_word),
                ),
            )
        return exact._vector_scale(
            result,
            (Fraction(1, len(word) - 1), Fraction(0)),
        )

    return coefficient, lambda: coefficient.cache_info().misses


def _labeled_coefficient(word: Word, atoms: AtomTable) -> ExactVector:
    values: dict[int, ExactVector] = {
        1 << position: atoms[index][2] for position, index in enumerate(word)
    }
    modes: dict[int, Mode] = {1 << position: atoms[index][1] for position, index in enumerate(word)}
    full_mask = (1 << len(word)) - 1
    for size in range(2, len(word) + 1):
        for mask in range(1, full_mask + 1):
            if mask.bit_count() != size:
                continue
            result = exact.ZERO_VECTOR
            submask = (mask - 1) & mask
            while submask:
                result = exact._vector_add(
                    result,
                    _bilinear_mode(
                        modes[submask],
                        values[submask],
                        modes[mask ^ submask],
                        values[mask ^ submask],
                    ),
                )
                submask = (submask - 1) & mask
            values[mask] = exact._vector_scale(
                result,
                (Fraction(1, size - 1), Fraction(0)),
            )
            low_bit = mask & -mask
            modes[mask] = exact._add_modes(modes[low_bit], modes[mask ^ low_bit])
    multiplicity = math.prod(math.factorial(value) for value in Counter(word).values())
    return exact._vector_scale(
        values[full_mask],
        (Fraction(1, multiplicity), Fraction(0)),
    )


class _PrimitiveValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    atom_count: PositiveInteger
    atom_table_digest: Digest
    determinant_gcd: Literal[1]
    word_table_digest: Digest
    representation_counts: tuple[tuple[NonnegativeInteger, ...], ...]
    raw_half_pair_counts: tuple[NonnegativeInteger, ...]
    witness_digest: Digest
    degree_two_digest: Digest
    c7_modes: tuple[Mode, Mode]
    c7_positive_coefficient: VectorText
    c7_negative_coefficient: VectorText
    c7_shell_digest: Digest
    structural_digest: Digest
    multiset_cache_misses: PositiveInteger


@cache
def _primitive_values() -> _PrimitiveValues:
    atoms = _atoms()
    tables = _word_tables(atoms)
    representation_counts = tuple(
        tuple(len(_representations(target, length, tables)) for target in PRIMITIVE_TARGETS)
        for length in range(1, MINIMUM_PRIMITIVE_WORD_LENGTH + 1)
    )
    coefficient, cache_misses = _multiset_coefficient_factory(atoms)
    planar_launch: ExactField = {mode: value for _, mode, value in atoms}
    degree_two: ExactField = {}
    for degree_two_word in itertools.combinations_with_replacement(range(len(atoms)), 2):
        exact._field_add_mode(
            degree_two,
            _mode_sum(degree_two_word, atoms),
            coefficient(degree_two_word),
        )
    if degree_two != exact._nonlinear(planar_launch):
        raise ValueError("the targeted recurrence failed its complete degree-two crosscheck")
    witness_rows: list[tuple[HorizontalCoordinate, Word]] = []
    totals: dict[HorizontalCoordinate, ExactVector] = {}
    for target in ACCESSIBLE_TARGETS:
        total = exact.ZERO_VECTOR
        for witness_word in _representations(target, MINIMUM_PRIMITIVE_WORD_LENGTH, tables):
            contribution = coefficient(witness_word)
            if contribution != _labeled_coefficient(witness_word, atoms):
                raise ValueError("the multiset and labeled recurrences disagree")
            total = exact._vector_add(total, contribution)
            witness_rows.append((target, witness_word))
        totals[target] = total
    positive = totals[(0, 1)]
    negative = totals[(0, -1)]
    if positive == exact.ZERO_VECTOR or negative != exact._vector_conjugate(positive):
        raise ValueError("the targeted c7 primitive pair vanished or lost Hermitian symmetry")
    positive_mode: Mode = (9, 46, 0)
    negative_mode: Mode = (-9, -46, 0)
    shell_field = {positive_mode: positive, negative_mode: negative}
    atom_payload = tuple(
        (coordinate, mode, _vector_text(value)) for coordinate, mode, value in atoms
    )
    atom_digest = _canonical_digest(atom_payload)
    word_digest = _word_table_digest(tables)
    witness_digest = _canonical_digest(tuple(witness_rows))
    degree_two_digest = generator._field_digest(degree_two)
    shell_digest = generator._field_digest(shell_field)
    structural_digest = _canonical_digest(
        (
            atom_digest,
            word_digest,
            representation_counts,
            witness_digest,
            degree_two_digest,
            _vector_text(positive),
            _vector_text(negative),
            shell_digest,
        )
    )
    return _PrimitiveValues(
        atom_count=len(atoms),
        atom_table_digest=atom_digest,
        determinant_gcd=_determinant_gcd(atoms),
        word_table_digest=word_digest,
        representation_counts=representation_counts,
        raw_half_pair_counts=tuple(
            _raw_half_pair_count(target, tables) for target in PRIMITIVE_TARGETS
        ),
        witness_digest=witness_digest,
        degree_two_digest=degree_two_digest,
        c7_modes=(positive_mode, negative_mode),
        c7_positive_coefficient=_vector_text(positive),
        c7_negative_coefficient=_vector_text(negative),
        c7_shell_digest=shell_digest,
        structural_digest=structural_digest,
        multiset_cache_misses=cache_misses(),
    )


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    proof_digest: Digest
    b56_proof_digest: Digest
    b56_test_digest: Digest
    exact_test_digest: Digest
    b92_proof_digest: Digest
    b92_test_digest: Digest
    b95_proof_digest: Digest
    b95_test_digest: Digest
    b95_review_digest: Digest
    b56_certificate_reconstructed: Literal[True]
    b92_certificate_reconstructed: Literal[True]
    b95_certificate_reconstructed: Literal[True]
    b95_review_verdict: Literal["ACCEPT. No actionable findings."]

    @model_validator(mode="after")
    def locks_and_reconstructs_every_available_source(self) -> Self:
        expected = (
            PROOF_DIGEST,
            SOURCE_B56_PROOF_DIGEST,
            SOURCE_B56_TEST_DIGEST,
            SOURCE_EXACT_TEST_DIGEST,
            SOURCE_B92_PROOF_DIGEST,
            SOURCE_B92_TEST_DIGEST,
            SOURCE_B95_PROOF_DIGEST,
            SOURCE_B95_TEST_DIGEST,
            SOURCE_B95_REVIEW_DIGEST,
        )
        observed = (
            self.proof_digest,
            self.b56_proof_digest,
            self.b56_test_digest,
            self.exact_test_digest,
            self.b92_proof_digest,
            self.b92_test_digest,
            self.b95_proof_digest,
            self.b95_test_digest,
            self.b95_review_digest,
        )
        actual = tuple(
            _digest(path)
            for path in (
                PROOF_PATH,
                SOURCE_B56_PROOF_PATH,
                SOURCE_B56_TEST_PATH,
                SOURCE_EXACT_TEST_PATH,
                SOURCE_B92_PROOF_PATH,
                SOURCE_B92_TEST_PATH,
                SOURCE_B95_PROOF_PATH,
                SOURCE_B95_TEST_PATH,
                SOURCE_B95_REVIEW_PATH,
            )
        )
        if observed != expected or actual != expected:
            raise ValueError("an available B96 source lock changed")
        if (
            b56._certificate().schema_version != "b56-attenuated-two-scale-launch-v1"
            or b92._certificate().schema_version != "b92-decreasing-radius-first-slab-v1"
            or b95._certificate().schema_version != "b95-lattice-shear-wiener-basin-v1"
            or self.b95_review_verdict not in SOURCE_B95_REVIEW_PATH.read_text()
        ):
            raise ValueError("an upstream certificate or B95 review failed reconstruction")
        return self


class RateGroupLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    launch_support_count: PositiveInteger
    launch_field_digest: Digest
    rate_group_count: PositiveInteger
    d1_mode_count: PositiveInteger
    center_mode_count: PositiveInteger
    center_non_shear_count: PositiveInteger
    rate_group_digest: Digest
    every_nonzero_group_retained: Literal[True]
    d1_has_no_shear_rows: Literal[True]

    @model_validator(mode="after")
    def reconstructs_literal_launch_and_complete_rate_groups(self) -> Self:
        launch = _launch()
        groups = _active_rate_groups(launch)
        d1_modes = {mode for mode, _ in groups}
        center_modes = set(launch) | d1_modes
        expected = (
            LAUNCH_SUPPORT_COUNT,
            LAUNCH_FIELD_DIGEST,
            RATE_GROUP_COUNT,
            D1_MODE_COUNT,
            CENTER_MODE_COUNT,
            CENTER_NON_SHEAR_COUNT,
            RATE_GROUP_DIGEST,
        )
        observed = (
            self.launch_support_count,
            self.launch_field_digest,
            self.rate_group_count,
            self.d1_mode_count,
            self.center_mode_count,
            self.center_non_shear_count,
            self.rate_group_digest,
        )
        reconstructed = (
            len(launch),
            _field_digest(launch),
            len(groups),
            len(d1_modes),
            len(center_modes),
            sum(mode[:2] != (0, 0) for mode in center_modes),
            _rate_group_digest(groups),
        )
        if observed != expected or reconstructed != expected:
            raise ValueError("the B56 launch or complete B92 rate-group ledger changed")
        if any(mode[:2] == (0, 0) for mode, _ in groups):
            raise ValueError("the D1 rate groups acquired a horizontal-mean row")
        return self


class CenterEnclosureLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    label: Literal["early_3e-7", "terminal_1e-6"]
    time: PositiveRational
    heat_a_up: Decimal
    heat_d_up: Decimal
    heat_r_up: Decimal
    d1_r_up: Decimal
    center_r_up: Decimal
    a_cap: PositiveRational
    d_cap: PositiveRational
    r_cap: PositiveRational
    enclosure_digest: Digest
    decimal_precision: PositiveInteger
    sqrt_denominator: PositiveInteger
    decimal_exp_correctly_rounded_then_adjacent_outward: Literal[True]
    exact_rates_and_rational_coefficients: Literal[True]
    rate_groups_aggregated_before_time_evaluation: Literal[True]
    center_is_finite_first_picard_only: Literal[True]
    float_only_center_accepted: Literal[False]

    @model_validator(mode="after")
    def reconstructs_directed_endpoint_enclosure(self) -> Self:
        if self.label == "early_3e-7":
            expected = (
                EARLY_TIME,
                EARLY_HEAT_A,
                EARLY_HEAT_D,
                EARLY_HEAT_R,
                EARLY_D1_R,
                EARLY_CENTER_R,
                EARLY_A_CAP,
                EARLY_D_CAP,
                EARLY_R_CAP,
                EARLY_ENCLOSURE_DIGEST,
            )
        else:
            expected = (
                TERMINAL_TIME,
                TERMINAL_HEAT_A,
                TERMINAL_HEAT_D,
                TERMINAL_HEAT_R,
                TERMINAL_D1_R,
                TERMINAL_CENTER_R,
                TERMINAL_A_CAP,
                TERMINAL_D_CAP,
                TERMINAL_R_CAP,
                TERMINAL_ENCLOSURE_DIGEST,
            )
        values = _center_values(self.time)
        observed = (
            self.time,
            self.heat_a_up,
            self.heat_d_up,
            self.heat_r_up,
            self.d1_r_up,
            self.center_r_up,
            self.a_cap,
            self.d_cap,
            self.r_cap,
            self.enclosure_digest,
        )
        reconstructed = (
            values.time,
            values.heat_a_up,
            values.heat_d_up,
            values.heat_r_up,
            values.d1_r_up,
            values.center_r_up,
            self.a_cap,
            self.d_cap,
            self.r_cap,
            values.enclosure_digest,
        )
        if observed != expected or reconstructed != expected:
            raise ValueError("a directed first-Picard center enclosure changed")
        if not (
            self.decimal_precision == DECIMAL_PRECISION
            and self.sqrt_denominator == SQRT_DENOMINATOR
            and Fraction(self.heat_a_up) < self.a_cap
            and Fraction(self.heat_d_up) < self.d_cap
            and Fraction(self.center_r_up) < self.r_cap
        ):
            raise ValueError("a strict directed A/D/R center cap did not close")
        return self


class TerminalB95GateLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    invariant_horizontal_gap: PositiveInteger
    center_a_cap: PositiveRational
    center_d_cap: PositiveRational
    center_r_cap: PositiveRational
    error_a_cap: PositiveRational
    error_d_cap: PositiveRational
    error_r_cap: PositiveRational
    full_a_cap: PositiveRational
    full_d_cap: PositiveRational
    full_r_cap: PositiveRational
    c_value: PositiveRational
    gate_left: PositiveRational
    strict_margin: PositiveRational
    error_box_is_full_tail: Literal[True]
    conclusion_conditional_on_error_box: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_general_b95_terminal_margin(self) -> Self:
        full_values = (
            self.center_a_cap + self.error_a_cap,
            self.center_d_cap + self.error_d_cap,
            self.center_r_cap + self.error_r_cap,
        )
        gate_left = (
            self.c_value
            + (full_values[0] + full_values[2] + full_values[2] ** 2 / (23 * self.c_value)) / 23
            + 2 * (full_values[1] + 4 * full_values[2] ** 2 / self.c_value) / 2_197
        )
        observed = (
            self.invariant_horizontal_gap,
            self.center_a_cap,
            self.center_d_cap,
            self.center_r_cap,
            self.error_a_cap,
            self.error_d_cap,
            self.error_r_cap,
            self.full_a_cap,
            self.full_d_cap,
            self.full_r_cap,
            self.c_value,
            self.gate_left,
            self.strict_margin,
        )
        expected = (
            INVARIANT_HORIZONTAL_GAP,
            TERMINAL_A_CAP,
            TERMINAL_D_CAP,
            TERMINAL_R_CAP,
            ERROR_A_CAP,
            ERROR_D_CAP,
            ERROR_R_CAP,
            FULL_A_CAP,
            FULL_D_CAP,
            FULL_R_CAP,
            B95_C,
            B95_GATE_LEFT,
            B95_GATE_MARGIN,
        )
        if observed != expected or not (
            full_values == (self.full_a_cap, self.full_d_cap, self.full_r_cap)
            and gate_left == self.gate_left
            and self.strict_margin == 1 - self.gate_left > 0
        ):
            raise ValueError("the exact conditional general-B95 terminal gate changed")
        return self


class PrimitiveFrontierLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    invariant_horizontal_gap: PositiveInteger
    atom_count: PositiveInteger
    atom_table_digest: Digest
    determinant_gcd: Literal[1]
    word_table_digest: Digest
    primitive_targets: tuple[HorizontalCoordinate, ...]
    representation_counts: tuple[tuple[NonnegativeInteger, ...], ...]
    minimum_primitive_word_length: PositiveInteger
    raw_half_pair_counts: tuple[NonnegativeInteger, ...]
    witness_digest: Digest
    degree_two_digest: Digest
    degree_two_full_crosscheck: Literal[True]
    c0_through_c6_primitive_absent: Literal[True]
    c7_primitive_absent: Literal[False]
    first_primitive_taylor_order: NonnegativeInteger
    c7_modes: tuple[Mode, Mode]
    c7_positive_coefficient: VectorText
    c7_negative_coefficient: VectorText
    c7_nonzero_pair: Literal[True]
    c7_hermitian_pair: Literal[True]
    c7_shell_digest: Digest
    structural_digest: Digest
    multiset_cache_misses: PositiveInteger
    full_c5_c6_c7_fields_constructed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_minimal_word_and_targeted_c7_pair(self) -> Self:
        values = _primitive_values()
        observed = (
            self.invariant_horizontal_gap,
            self.atom_count,
            self.atom_table_digest,
            self.determinant_gcd,
            self.word_table_digest,
            self.primitive_targets,
            self.representation_counts,
            self.minimum_primitive_word_length,
            self.raw_half_pair_counts,
            self.witness_digest,
            self.degree_two_digest,
            self.first_primitive_taylor_order,
            self.c7_modes,
            self.c7_positive_coefficient,
            self.c7_negative_coefficient,
            self.c7_shell_digest,
            self.structural_digest,
            self.multiset_cache_misses,
        )
        expected = (
            INVARIANT_HORIZONTAL_GAP,
            40,
            EXPECTED_ATOM_TABLE_DIGEST,
            1,
            EXPECTED_WORD_TABLE_DIGEST,
            PRIMITIVE_TARGETS,
            EXPECTED_REPRESENTATION_COUNTS,
            MINIMUM_PRIMITIVE_WORD_LENGTH,
            EXPECTED_RAW_HALF_PAIR_COUNTS,
            EXPECTED_WITNESS_DIGEST,
            EXPECTED_DEGREE_TWO_DIGEST,
            FIRST_PRIMITIVE_TAYLOR_ORDER,
            ((9, 46, 0), (-9, -46, 0)),
            EXPECTED_C7_COEFFICIENT,
            EXPECTED_C7_COEFFICIENT,
            EXPECTED_C7_SHELL_DIGEST,
            EXPECTED_STRUCTURAL_DIGEST,
            EXPECTED_MULTIISET_CACHE_MISSES,
        )
        reconstructed = (
            INVARIANT_HORIZONTAL_GAP,
            values.atom_count,
            values.atom_table_digest,
            values.determinant_gcd,
            values.word_table_digest,
            PRIMITIVE_TARGETS,
            values.representation_counts,
            MINIMUM_PRIMITIVE_WORD_LENGTH,
            values.raw_half_pair_counts,
            values.witness_digest,
            values.degree_two_digest,
            FIRST_PRIMITIVE_TAYLOR_ORDER,
            values.c7_modes,
            values.c7_positive_coefficient,
            values.c7_negative_coefficient,
            values.c7_shell_digest,
            values.structural_digest,
            values.multiset_cache_misses,
        )
        if observed != expected or reconstructed != expected:
            raise ValueError("the primitive word frontier or targeted c7 pair changed")
        if not (
            all(not any(row) for row in self.representation_counts[:-1])
            and self.representation_counts[-1] == (2, 2, 0, 0)
            and self.minimum_primitive_word_length == 8
            and self.first_primitive_taylor_order == 7
            and self.c7_positive_coefficient[2][0] != "0/1"
        ):
            raise ValueError("primitive absence or targeted c7 nonvanishing is false")
        return self


class TruthBoundaryLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    exact_finite_center_certified: Literal[True]
    full_tail_endpoint_error_certified: Literal[False]
    b56_trajectory_b95_entry_proved: Literal[False]
    b95_continuation_invoked_unconditionally: Literal[False]
    float_only_evidence_accepted: Literal[False]
    formal_taylor_terms_are_trajectory_bounds: Literal[False]
    formal_c7_term_compared_to_first_picard_center: Literal[False]
    taylor_convergence_or_remainder_proved: Literal[False]
    first_entry_or_maximality_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_claimed: Literal[False]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def locks_frontier_scope(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B96 frontier truth boundary changed")
        return self


class B96FirstPicardEntryFrontierCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b96-first-picard-entry-frontier-v1"]
    sources: SourceLocks
    rate_groups: RateGroupLedger
    early_center: CenterEnclosureLedger
    terminal_center: CenterEnclosureLedger
    terminal_gate: TerminalB95GateLedger
    primitive: PrimitiveFrontierLedger
    scope: TruthBoundaryLedger

    @model_validator(mode="after")
    def locks_cross_ledger_semantics(self) -> Self:
        if not (
            self.schema_version == SCHEMA_VERSION
            and self.early_center.label == "early_3e-7"
            and self.terminal_center.label == "terminal_1e-6"
            and self.terminal_center.r_cap == self.terminal_gate.center_r_cap
            and self.primitive.invariant_horizontal_gap
            == self.terminal_gate.invariant_horizontal_gap
            and self.scope.exact_finite_center_certified
            and not self.scope.full_tail_endpoint_error_certified
        ):
            raise ValueError("the cross-ledger B96 truth boundary changed")
        return self


@cache
def _certificate() -> B96FirstPicardEntryFrontierCertificate:
    return B96FirstPicardEntryFrontierCertificate(
        schema_version=SCHEMA_VERSION,
        sources=SourceLocks(
            proof_digest=PROOF_DIGEST,
            b56_proof_digest=SOURCE_B56_PROOF_DIGEST,
            b56_test_digest=SOURCE_B56_TEST_DIGEST,
            exact_test_digest=SOURCE_EXACT_TEST_DIGEST,
            b92_proof_digest=SOURCE_B92_PROOF_DIGEST,
            b92_test_digest=SOURCE_B92_TEST_DIGEST,
            b95_proof_digest=SOURCE_B95_PROOF_DIGEST,
            b95_test_digest=SOURCE_B95_TEST_DIGEST,
            b95_review_digest=SOURCE_B95_REVIEW_DIGEST,
            b56_certificate_reconstructed=True,
            b92_certificate_reconstructed=True,
            b95_certificate_reconstructed=True,
            b95_review_verdict="ACCEPT. No actionable findings.",
        ),
        rate_groups=RateGroupLedger(
            launch_support_count=LAUNCH_SUPPORT_COUNT,
            launch_field_digest=LAUNCH_FIELD_DIGEST,
            rate_group_count=RATE_GROUP_COUNT,
            d1_mode_count=D1_MODE_COUNT,
            center_mode_count=CENTER_MODE_COUNT,
            center_non_shear_count=CENTER_NON_SHEAR_COUNT,
            rate_group_digest=RATE_GROUP_DIGEST,
            every_nonzero_group_retained=True,
            d1_has_no_shear_rows=True,
        ),
        early_center=CenterEnclosureLedger(
            label="early_3e-7",
            time=EARLY_TIME,
            heat_a_up=EARLY_HEAT_A,
            heat_d_up=EARLY_HEAT_D,
            heat_r_up=EARLY_HEAT_R,
            d1_r_up=EARLY_D1_R,
            center_r_up=EARLY_CENTER_R,
            a_cap=EARLY_A_CAP,
            d_cap=EARLY_D_CAP,
            r_cap=EARLY_R_CAP,
            enclosure_digest=EARLY_ENCLOSURE_DIGEST,
            decimal_precision=DECIMAL_PRECISION,
            sqrt_denominator=SQRT_DENOMINATOR,
            decimal_exp_correctly_rounded_then_adjacent_outward=True,
            exact_rates_and_rational_coefficients=True,
            rate_groups_aggregated_before_time_evaluation=True,
            center_is_finite_first_picard_only=True,
            float_only_center_accepted=False,
        ),
        terminal_center=CenterEnclosureLedger(
            label="terminal_1e-6",
            time=TERMINAL_TIME,
            heat_a_up=TERMINAL_HEAT_A,
            heat_d_up=TERMINAL_HEAT_D,
            heat_r_up=TERMINAL_HEAT_R,
            d1_r_up=TERMINAL_D1_R,
            center_r_up=TERMINAL_CENTER_R,
            a_cap=TERMINAL_A_CAP,
            d_cap=TERMINAL_D_CAP,
            r_cap=TERMINAL_R_CAP,
            enclosure_digest=TERMINAL_ENCLOSURE_DIGEST,
            decimal_precision=DECIMAL_PRECISION,
            sqrt_denominator=SQRT_DENOMINATOR,
            decimal_exp_correctly_rounded_then_adjacent_outward=True,
            exact_rates_and_rational_coefficients=True,
            rate_groups_aggregated_before_time_evaluation=True,
            center_is_finite_first_picard_only=True,
            float_only_center_accepted=False,
        ),
        terminal_gate=TerminalB95GateLedger(
            invariant_horizontal_gap=INVARIANT_HORIZONTAL_GAP,
            center_a_cap=TERMINAL_A_CAP,
            center_d_cap=TERMINAL_D_CAP,
            center_r_cap=TERMINAL_R_CAP,
            error_a_cap=ERROR_A_CAP,
            error_d_cap=ERROR_D_CAP,
            error_r_cap=ERROR_R_CAP,
            full_a_cap=FULL_A_CAP,
            full_d_cap=FULL_D_CAP,
            full_r_cap=FULL_R_CAP,
            c_value=B95_C,
            gate_left=B95_GATE_LEFT,
            strict_margin=B95_GATE_MARGIN,
            error_box_is_full_tail=True,
            conclusion_conditional_on_error_box=True,
        ),
        primitive=PrimitiveFrontierLedger(
            invariant_horizontal_gap=INVARIANT_HORIZONTAL_GAP,
            atom_count=40,
            atom_table_digest=EXPECTED_ATOM_TABLE_DIGEST,
            determinant_gcd=1,
            word_table_digest=EXPECTED_WORD_TABLE_DIGEST,
            primitive_targets=PRIMITIVE_TARGETS,
            representation_counts=EXPECTED_REPRESENTATION_COUNTS,
            minimum_primitive_word_length=MINIMUM_PRIMITIVE_WORD_LENGTH,
            raw_half_pair_counts=EXPECTED_RAW_HALF_PAIR_COUNTS,
            witness_digest=EXPECTED_WITNESS_DIGEST,
            degree_two_digest=EXPECTED_DEGREE_TWO_DIGEST,
            degree_two_full_crosscheck=True,
            c0_through_c6_primitive_absent=True,
            c7_primitive_absent=False,
            first_primitive_taylor_order=FIRST_PRIMITIVE_TAYLOR_ORDER,
            c7_modes=((9, 46, 0), (-9, -46, 0)),
            c7_positive_coefficient=EXPECTED_C7_COEFFICIENT,
            c7_negative_coefficient=EXPECTED_C7_COEFFICIENT,
            c7_nonzero_pair=True,
            c7_hermitian_pair=True,
            c7_shell_digest=EXPECTED_C7_SHELL_DIGEST,
            structural_digest=EXPECTED_STRUCTURAL_DIGEST,
            multiset_cache_misses=EXPECTED_MULTIISET_CACHE_MISSES,
            full_c5_c6_c7_fields_constructed=False,
        ),
        scope=TruthBoundaryLedger(
            exact_finite_center_certified=True,
            full_tail_endpoint_error_certified=False,
            b56_trajectory_b95_entry_proved=False,
            b95_continuation_invoked_unconditionally=False,
            float_only_evidence_accepted=False,
            formal_taylor_terms_are_trajectory_bounds=False,
            formal_c7_term_compared_to_first_picard_center=False,
            taylor_convergence_or_remainder_proved=False,
            first_entry_or_maximality_proved=False,
            arbitrary_data_regularity_proved=False,
            clay_solution_claimed=False,
            nonclaims=NONCLAIMS,
        ),
    )


def test_b96_certificate_reconstructs_and_round_trips() -> None:
    certificate = _certificate()
    replay = B96FirstPicardEntryFrontierCertificate.model_validate_json(
        certificate.model_dump_json()
    )
    assert replay == certificate
    with pytest.raises(ValidationError):
        certificate.schema_version = "forged"  # type: ignore[misc,assignment]


def test_b96_rejects_source_and_missing_rate_group_forgeries() -> None:
    certificate = _certificate()
    source_payload = _model_payload(certificate.sources)
    source_payload["proof_digest"] = "0" * 64
    with pytest.raises(ValidationError):
        SourceLocks.model_validate(source_payload)

    source_payload = _model_payload(certificate.sources)
    source_payload["b95_review_digest"] = "0" * 64
    with pytest.raises(ValidationError):
        SourceLocks.model_validate(source_payload)

    group_payload = _model_payload(certificate.rate_groups)
    group_payload["rate_group_count"] = RATE_GROUP_COUNT - 1
    with pytest.raises(ValidationError):
        RateGroupLedger.model_validate(group_payload)

    groups = _active_rate_groups(_launch())
    missing = dict(groups)
    missing.pop(next(iter(sorted(missing))))
    assert len(missing) == RATE_GROUP_COUNT - 1
    assert _rate_group_digest(missing) != RATE_GROUP_DIGEST


def test_b96_rejects_directed_center_and_terminal_gate_forgeries() -> None:
    certificate = _certificate()
    center_payload = _model_payload(certificate.terminal_center)
    center_payload["float_only_center_accepted"] = True
    with pytest.raises(ValidationError):
        CenterEnclosureLedger.model_validate(center_payload)

    center_payload = _model_payload(certificate.early_center)
    center_payload["d1_r_up"] = Decimal(0)
    with pytest.raises(ValidationError):
        CenterEnclosureLedger.model_validate(center_payload)

    gate_payload = _model_payload(certificate.terminal_gate)
    gate_payload["invariant_horizontal_gap"] = 186_745
    with pytest.raises(ValidationError):
        TerminalB95GateLedger.model_validate(gate_payload)

    gate_payload = _model_payload(certificate.terminal_gate)
    gate_payload["strict_margin"] = Fraction(0)
    with pytest.raises(ValidationError):
        TerminalB95GateLedger.model_validate(gate_payload)


def test_b96_rejects_primitive_frontier_and_truth_boundary_forgeries() -> None:
    certificate = _certificate()
    primitive_payload = _model_payload(certificate.primitive)
    primitive_payload["c7_primitive_absent"] = True
    with pytest.raises(ValidationError):
        PrimitiveFrontierLedger.model_validate(primitive_payload)

    primitive_payload = _model_payload(certificate.primitive)
    primitive_payload["minimum_primitive_word_length"] = 7
    with pytest.raises(ValidationError):
        PrimitiveFrontierLedger.model_validate(primitive_payload)

    scope_payload = _model_payload(certificate.scope)
    scope_payload["full_tail_endpoint_error_certified"] = True
    with pytest.raises(ValidationError):
        TruthBoundaryLedger.model_validate(scope_payload)

    scope_payload = _model_payload(certificate.scope)
    scope_payload["nonclaims"] = NONCLAIMS[:-1]
    with pytest.raises(ValidationError):
        TruthBoundaryLedger.model_validate(scope_payload)


def test_b96_proof_record_preserves_promoted_results_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "**B96 non-entry verdict:**",
        "## 3. Promoted directed center at `t=3e-7`",
        "The permanent executable independently reconstructs all 630 exact rate groups",
        "### Permanent directed center gate",
        "c7bf2a6e40d513bc24d940522969b9fc6972b4edf74eefd1dd82301082c9b9df",
        "the entire primitive horizontal shell is absent in c0,...,c6.",
        "### Formal `t^7` diagnostics only",
        "It is not evidence that B95 entry fails.",
        "no complete remainder enclosure through `T3` or `T6`",
        "no arbitrary-data regularity, singularity or blowup result, maximality",
        "statement, or Clay Millennium problem solution.",
    )
    for phrase in required_phrases:
        assert phrase in proof
