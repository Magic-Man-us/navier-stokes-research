from __future__ import annotations

import hashlib
import json
import math
import re
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Mode = tuple[int, int, int]
type Gaussian = tuple[Fraction, Fraction]
type ExactVector = tuple[Gaussian, Gaussian, Gaussian]
type ExactField = dict[Mode, ExactVector]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type RationalText = Annotated[str, Field(pattern=r"^-?[0-9]+/[1-9][0-9]*$")]
type SourceLockPair = tuple[NonemptyText, Digest]
type ModelPayload = dict[str, object]

REPLAY_SCHEMA: Literal["b132-b125-c2-local-wiener-replay-v1"] = (
    "b132-b125-c2-local-wiener-replay-v1"
)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
T3 = Fraction(3, 10_000_000)
ZERO_GAUSSIAN: Gaussian = (Fraction(), Fraction())
ZERO_VECTOR: ExactVector = (ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN)
IMAGINARY_UNIT: Gaussian = (Fraction(), Fraction(1))

SOURCE_LOCKS: tuple[SourceLockPair, ...] = (
    (
        "proofs/b132-b125-c2-aposteriori-no-go.md",
        "2ea85e5f3345deb92baa22bc124b52d910dcc401366cf555bf25c3e487dc9299",
    ),
    (
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "tests/test_b125_fixed_vertical_band_global_center.py",
        "b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577",
    ),
    (
        "research/b126-fixed-band-source-relative-energy.md",
        "1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31",
    ),
    (
        "research/b128-aposteriori-strong-solution-audit.md",
        "caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a",
    ),
    (
        "proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        "tests/test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
)

PUBLIC_SOURCE_ROWS: tuple[SourceLockPair, ...] = (
    (
        "./proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "./proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        "./research/b126-fixed-band-source-relative-energy.md",
        "1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31",
    ),
    (
        "./research/b128-aposteriori-strong-solution-audit.md",
        "caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a",
    ),
    (
        "./tests/test_b125_fixed_vertical_band_global_center.py",
        "b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577",
    ),
    (
        "./tests/test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        "./tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        "/tmp/dashti-robinson-0701341.pdf",
        "e26208c756d7cfa1021b9cff8dd9cb698f98609c20d1ee01aa4d8dbb17750264",
    ),
    (
        "/tmp/morosi-pizzocchero-1405.3421.pdf",
        "8dc5ab466febfce92d18005843a9cbdfdb68dd3d7ef6cdea101c8190e200abc3",
    ),
)

# Each row is x,y,z followed by (real numerator, real denominator,
# imaginary numerator, imaginary denominator) for the three components.
LAUNCH_ROWS: tuple[tuple[int, ...], ...] = tuple(
    tuple(row)
    for row in [
        [-35152, -4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1],
        [-35152, 4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1],
        [-30758, -17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 200, 9, 0, 1],
        [-17576, -30758, 0, 0, 1, 0, 1, 0, 1, 0, 1, 280, 9, 0, 1],
        [-17576, -2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1],
        [-17576, 2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1],
        [-15379, -8788, 0, 0, 1, 0, 1, 0, 1, 0, 1, 100, 1, 0, 1],
        [
            -13858,
            -1014,
            0,
            -8200377792068800,
            3979371285238477,
            0,
            1,
            336215489474820800,
            11938113855715431,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            -13182,
            -4394,
            0,
            1066610001214948851050,
            35814341567146293,
            0,
            1,
            -1066610001214948851050,
            11938113855715431,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [-13182, 4394, 0, -268034, 9, 0, 1, -268034, 3, 0, 1, 0, 1, 0, 1],
        [
            -12402,
            -6266,
            0,
            -152022388299121600,
            11938113855715431,
            0,
            1,
            100296928379918400,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            -9038,
            -10554,
            0,
            -85351861161236800,
            3979371285238477,
            0,
            1,
            219275190783188800,
            11938113855715431,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [-8788, -15379, 0, 0, 1, 0, 1, 0, 1, 0, 1, 140, 1, 0, 1],
        [
            -6929,
            -507,
            0,
            -36901700064309600,
            3979371285238477,
            0,
            1,
            504323234212231200,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            -6591,
            -2197,
            0,
            533305000607474425525,
            3979371285238477,
            0,
            1,
            -1599915001822423276575,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [-6591, 2197, 0, -134017, 1, 0, 1, -402051, 1, 0, 1, 0, 1, 0, 1],
        [
            -6201,
            -3133,
            0,
            -228033582448682400,
            3979371285238477,
            0,
            1,
            451336177709632800,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            -4519,
            -5277,
            0,
            -384083375225565600,
            3979371285238477,
            0,
            1,
            328912786174783200,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [-4394, -35152, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, -640, 9],
        [-2197, -17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, -320, 1],
        [0, 0, -2, 2, 9, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1],
        [0, 0, -1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1],
        [0, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1],
        [0, 0, 2, 2, 9, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1],
        [2197, 17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 320, 1],
        [4394, 35152, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 640, 9],
        [
            4519,
            5277,
            0,
            -384083375225565600,
            3979371285238477,
            0,
            1,
            328912786174783200,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            6201,
            3133,
            0,
            -228033582448682400,
            3979371285238477,
            0,
            1,
            451336177709632800,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [6591, -2197, 0, -134017, 1, 0, 1, -402051, 1, 0, 1, 0, 1, 0, 1],
        [
            6591,
            2197,
            0,
            533305000607474425525,
            3979371285238477,
            0,
            1,
            -1599915001822423276575,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            6929,
            507,
            0,
            -36901700064309600,
            3979371285238477,
            0,
            1,
            504323234212231200,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [8788, 15379, 0, 0, 1, 0, 1, 0, 1, 0, 1, 140, 1, 0, 1],
        [
            9038,
            10554,
            0,
            -85351861161236800,
            3979371285238477,
            0,
            1,
            219275190783188800,
            11938113855715431,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            12402,
            6266,
            0,
            -152022388299121600,
            11938113855715431,
            0,
            1,
            100296928379918400,
            3979371285238477,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [13182, -4394, 0, -268034, 9, 0, 1, -268034, 3, 0, 1, 0, 1, 0, 1],
        [
            13182,
            4394,
            0,
            1066610001214948851050,
            35814341567146293,
            0,
            1,
            -1066610001214948851050,
            11938113855715431,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [
            13858,
            1014,
            0,
            -8200377792068800,
            3979371285238477,
            0,
            1,
            336215489474820800,
            11938113855715431,
            0,
            1,
            0,
            1,
            0,
            1,
        ],
        [15379, 8788, 0, 0, 1, 0, 1, 0, 1, 0, 1, 100, 1, 0, 1],
        [17576, -2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1],
        [17576, 2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1],
        [17576, 30758, 0, 0, 1, 0, 1, 0, 1, 0, 1, 280, 9, 0, 1],
        [30758, 17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 200, 9, 0, 1],
        [35152, -4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1],
        [35152, 4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1],
    ]
)

ORIGINAL_REPLAY_DIGEST: Digest = "8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed"
PUBLIC_REPLAY_DIGEST: Digest = "8a904c6f77575a54fc971bcf6ce8ee30e093abd3d4f7beaa496fc409224c8751"
ORIGINAL_REPORT_DIGEST: Digest = "d378380a49b4e59d1b564fb6c603da9c139eddbbe513deb15d93260992c8d87e"
ORIGINAL_REPLAY_SOURCE_DIGEST: Digest = (
    "56b6de9871349d42599c77d1a5c8434deb560e09d6cdd12d39e83657e5e72473"
)
ORIGINAL_REVIEW_DIGEST: Digest = "46bbfd3d6c214da213c76b961426fe1fd57174caa42a7144121bc473471d4071"


def sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources() -> tuple[SourceLockPair, ...]:
    rows: list[SourceLockPair] = []
    for relative_path, expected in SOURCE_LOCKS:
        actual = sha256(REPOSITORY_ROOT / relative_path)
        if actual != expected:
            raise ValueError(f"source hash drift for {relative_path}: {actual}")
        rows.append((relative_path, actual))
    return tuple(rows)


def gaussian_add(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def gaussian_subtract(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] - right[0], left[1] - right[1]


def gaussian_multiply(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def gaussian_scale(value: Gaussian, scalar: Fraction) -> Gaussian:
    return value[0] * scalar, value[1] * scalar


def vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return tuple(
        gaussian_add(left_component, right_component)
        for left_component, right_component in zip(left, right, strict=True)
    )  # type: ignore[return-value]


def vector_subtract(left: ExactVector, right: ExactVector) -> ExactVector:
    return tuple(
        gaussian_subtract(left_component, right_component)
        for left_component, right_component in zip(left, right, strict=True)
    )  # type: ignore[return-value]


def vector_scale(value: ExactVector, scalar: Gaussian) -> ExactVector:
    return tuple(gaussian_multiply(scalar, component) for component in value)  # type: ignore[return-value]


def vector_cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        gaussian_subtract(
            gaussian_multiply(left[1], right[2]),
            gaussian_multiply(left[2], right[1]),
        ),
        gaussian_subtract(
            gaussian_multiply(left[2], right[0]),
            gaussian_multiply(left[0], right[2]),
        ),
        gaussian_subtract(
            gaussian_multiply(left[0], right[1]),
            gaussian_multiply(left[1], right[0]),
        ),
    )


def vector_dot(left: ExactVector, right: ExactVector) -> Gaussian:
    result = ZERO_GAUSSIAN
    for left_component, right_component in zip(left, right, strict=True):
        result = gaussian_add(result, gaussian_multiply(left_component, right_component))
    return result


def mode_vector(mode: Mode) -> ExactVector:
    return tuple((Fraction(component), Fraction()) for component in mode)  # type: ignore[return-value]


def mode_squared(mode: Mode) -> int:
    return sum(component * component for component in mode)


def field_add_mode(field: ExactField, mode: Mode, value: ExactVector) -> None:
    combined = vector_add(field.get(mode, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(mode, None)
    else:
        field[mode] = combined


def field_add(left: ExactField, right: ExactField) -> ExactField:
    result = dict(left)
    for mode, value in right.items():
        field_add_mode(result, mode, value)
    return result


def project_mode(mode: Mode, value: ExactVector) -> ExactVector:
    if mode == (0, 0, 0):
        return value
    longitudinal = vector_dot(mode_vector(mode), value)
    denominator = mode_squared(mode)
    correction = tuple(
        gaussian_scale(longitudinal, Fraction(component, denominator)) for component in mode
    )
    return vector_subtract(value, correction)  # type: ignore[arg-type]


def bilinear(left: ExactField, right: ExactField) -> ExactField:
    right_curl = {
        mode: vector_scale(vector_cross(mode_vector(mode), value), IMAGINARY_UNIT)
        for mode, value in right.items()
    }
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right_curl.items():
            output_mode = tuple(
                left_coordinate + right_coordinate
                for left_coordinate, right_coordinate in zip(left_mode, right_mode, strict=True)
            )
            projected = project_mode(output_mode, vector_cross(left_value, right_value))  # type: ignore[arg-type]
            if projected != ZERO_VECTOR:
                field_add_mode(result, output_mode, projected)  # type: ignore[arg-type]
    return result


def nonlinear(field: ExactField) -> ExactField:
    return bilinear(field, field)


def linearized_nonlinear(field: ExactField, direction: ExactField) -> ExactField:
    return field_add(bilinear(direction, field), bilinear(field, direction))


def laplacian(field: ExactField) -> ExactField:
    result: ExactField = {}
    for mode, value in field.items():
        scaled = vector_scale(value, (Fraction(-mode_squared(mode)), Fraction()))
        if scaled != ZERO_VECTOR:
            result[mode] = scaled
    return result


def restrict_band(field: ExactField, band: int, exterior: bool = False) -> ExactField:
    return {mode: value for mode, value in field.items() if (abs(mode[2]) > band) == exterior}


def reconstruct_launch(rows: tuple[tuple[int, ...], ...] = LAUNCH_ROWS) -> ExactField:
    result: ExactField = {}
    for row in rows:
        mode = tuple(row[:3])
        values = row[3:]
        vector = tuple(
            (
                Fraction(values[index], values[index + 1]),
                Fraction(values[index + 2], values[index + 3]),
            )
            for index in range(0, 12, 4)
        )
        result[mode] = vector  # type: ignore[index,assignment]
    return result


def field_digest(field: ExactField) -> str:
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


def vector_component_l1(value: ExactVector) -> Fraction:
    return sum((abs(real) + abs(imaginary) for real, imaginary in value), Fraction())


def field_l2_squared(field: ExactField) -> Fraction:
    return sum(
        (real**2 + imaginary**2 for value in field.values() for real, imaginary in value),
        Fraction(),
    )


def ceil_mode_length(mode: Mode) -> int:
    squared = mode_squared(mode)
    lower = math.isqrt(squared)
    return lower if lower * lower == squared else lower + 1


def wiener_upper(field: ExactField, order: int) -> Fraction:
    return sum(
        (
            Fraction(ceil_mode_length(mode) ** order) * vector_component_l1(value)
            for mode, value in field.items()
        ),
        Fraction(),
    )


def strongest_scalar(field: ExactField) -> tuple[Fraction, Mode, int, int, Fraction]:
    candidates: list[tuple[Fraction, Mode, int, int, Fraction]] = []
    for mode, vector in field.items():
        for component_index, component in enumerate(vector):
            for part, value in enumerate(component):
                if value:
                    candidates.append((abs(value), mode, component_index, part, value))
    return max(candidates, key=lambda row: (row[0], row[1], row[2], row[3]))


def fraction_text(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def canonical_json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SourceLock(FrozenModel):
    relative_path: NonemptyText
    sha256: Digest


class SourceLedger(FrozenModel):
    locks: tuple[SourceLock, ...]
    lock_count: PositiveInteger
    lock_digest: Digest

    @model_validator(mode="after")
    def reconstructs_permanent_locks(self) -> Self:
        pairs = tuple((lock.relative_path, lock.sha256) for lock in self.locks)
        if pairs != SOURCE_LOCKS:
            raise ValueError("the ordered permanent source locks drifted")
        if self.lock_count != len(SOURCE_LOCKS):
            raise ValueError("the permanent source-lock count drifted")
        if self.lock_digest != source_lock_digest(self.locks):
            raise ValueError("the permanent source-lock digest drifted")
        return self


class SignLedger(FrozenModel):
    projected_equation_nonlinearity: Literal[1]
    full_equation_residual_g2_factor: Literal[-1]
    correction_equation_g2_factor: Literal[1]


class FieldDigestLedger(FrozenModel):
    count: PositiveInteger
    digest: Digest


class FirstJetLedger(FieldDigestLedger):
    witness_mode: Mode
    component_index: Literal[1]
    complex_part: Literal[0]
    signed_derivative: RationalText


class SecondJetLedger(FieldDigestLedger):
    witness_real: RationalText
    witness_imaginary: RationalText


class LocalSourceLedger(FrozenModel):
    w5_initial_upper: RationalText
    w5_cap: RationalText
    tau5: RationalText
    g2_second_scalar_cap: RationalText
    delta: RationalText
    E1_lower: RationalText
    E1_lower_gt_10_200: Literal[True] = Field(alias="E1_lower_gt_10^-200")


class DR1Ledger(FrozenModel):
    launch_l2_squared: RationalText
    launch_l2_integer_upper: PositiveInteger
    center_mode: Mode
    center_derivative_cap: RationalText
    persistence_time: RationalText
    center_component_lower: RationalText
    h1_center_lower: RationalText
    I4_lower: RationalText
    beta1_lower: RationalText
    beta1_lower_gt_1000: Literal[True]
    classification_T3_T35_T4_T6: Literal["RIGOROUS_FAIL"]


class MP3Ledger(FrozenModel):
    center_mode: Mode
    D4_lower: RationalText
    residual_seed_at_delta_lower: RationalText
    linear_exponent_lower: RationalText
    linear_exponent_lower_gt_4000: Literal[True]
    blowup_time_upper: RationalText
    classification_T3_T35_T4_T6: Literal["RIGOROUS_FAIL"]


class B132Facts(FrozenModel):
    schema_version: Literal["b132-b125-c2-local-wiener-replay-v1"] = Field(alias="schema")
    source_locks: tuple[SourceLockPair, ...]
    signs: SignLedger
    launch: FieldDigestLedger
    g2_at_zero_is_zero: Literal[True]
    g2_prime: FirstJetLedger
    g2_second_launch_jet: SecondJetLedger
    local_g2_second_derivative: LocalSourceLedger
    DR1: DR1Ledger
    MP3: MP3Ledger

    @model_validator(mode="after")
    def proves_the_reviewed_exact_comparisons(self) -> Self:
        if self.source_locks != PUBLIC_SOURCE_ROWS:
            raise ValueError("the public source paths or checksums drifted")
        if (self.launch.count, self.launch.digest) != (
            44,
            "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4",
        ):
            raise ValueError("the literal B56 launch oracle drifted")
        derivative = Fraction(self.g2_prime.signed_derivative)
        expected_derivative = Fraction(
            30_889_936_520_125_956_292_726_796_700,
            3_979_371_285_238_477,
        )
        if (
            self.g2_prime.count,
            self.g2_prime.digest,
            self.g2_prime.witness_mode,
            derivative,
        ) != (
            160,
            "3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508",
            (6591, 2197, 3),
            expected_derivative,
        ):
            raise ValueError("the exact first source jet or strongest scalar drifted")
        expected_second = (
            Fraction(
                -2_981_996_780_994_818_140_606_369_664_322_573_000,
                3_979_371_285_238_477,
            ),
            Fraction(
                -503_333_496_465_815_717_648_812_394_928_425,
                3_979_371_285_238_477,
            ),
        )
        if (
            self.g2_second_launch_jet.count,
            self.g2_second_launch_jet.digest,
            Fraction(self.g2_second_launch_jet.witness_real),
            Fraction(self.g2_second_launch_jet.witness_imaginary),
        ) != (
            2_952,
            "4cc35e203f0fa0dc9e997dea60b3c4c2a0efee88d6de0855e4f01035178b3908",
            *expected_second,
        ):
            raise ValueError("the exact second launch jet drifted")
        initial = Fraction(self.local_g2_second_derivative.w5_initial_upper)
        cap = Fraction(self.local_g2_second_derivative.w5_cap)
        tau5 = Fraction(self.local_g2_second_derivative.tau5)
        second_cap = Fraction(self.local_g2_second_derivative.g2_second_scalar_cap)
        delta = Fraction(self.local_g2_second_derivative.delta)
        e1_lower = Fraction(self.local_g2_second_derivative.E1_lower)
        p0 = cap + cap**2
        p1 = cap + 2 * cap**2
        p2 = cap + 4 * cap**2
        p3 = cap + 8 * cap**2
        c_second_0 = p2 + cap * (p0 + p1)
        c_second_1 = p3 + cap * (p0 + 2 * p1 + p2)
        expected_second_cap = c_second_0 * cap + 2 * p0 * p1 + cap * c_second_1
        frequency_lower = math.isqrt(mode_squared(self.g2_prime.witness_mode))
        if (
            cap != 2 * initial
            or tau5 != Fraction(1, 576 * initial**2)
            or second_cap != expected_second_cap
            or delta != min(tau5, derivative / (2 * second_cap))
            or e1_lower != Fraction(frequency_lower) * derivative * delta**2 / 4
            or not 0 < delta < T3
            or not e1_lower > Fraction(1, 10**200)
        ):
            raise ValueError("the exact local DR1 source lower bound drifted")
        launch_l2_squared = Fraction(self.DR1.launch_l2_squared)
        center_derivative_cap = Fraction(self.DR1.center_derivative_cap)
        persistence_time = Fraction(self.DR1.persistence_time)
        center_component_lower = Fraction(self.DR1.center_component_lower)
        h1_center_lower = Fraction(self.DR1.h1_center_lower)
        i4_lower = Fraction(self.DR1.I4_lower)
        beta1_lower = Fraction(self.DR1.beta1_lower)
        center_rate = mode_squared(self.DR1.center_mode)
        center_length_lower = math.isqrt(center_rate)
        expected_center_cap = (
            center_rate * self.DR1.launch_l2_integer_upper
            + (center_length_lower + 1) * self.DR1.launch_l2_integer_upper**2
        )
        if (
            self.DR1.center_mode != (6591, -2197, 0)
            or not launch_l2_squared < self.DR1.launch_l2_integer_upper**2
            or center_derivative_cap != expected_center_cap
            or persistence_time != Fraction(402_051, 2 * expected_center_cap)
            or center_component_lower != Fraction(402_051, 2)
            or h1_center_lower != center_length_lower * center_component_lower
            or i4_lower != persistence_time * h1_center_lower**4
            or beta1_lower != Fraction(27 * 10**12, 4) * i4_lower
            or not delta < persistence_time < T3
            or not beta1_lower > 1000
        ):
            raise ValueError("the exact DR1 center persistence comparison drifted")
        requested_horizons = (
            Fraction(3, 10_000_000),
            Fraction(7, 20_000_000),
            Fraction(1, 2_500_000),
            Fraction(1, 1_000_000),
        )
        haar_power_lower = Fraction(72, 5)
        if (
            not 72 * haar_power_lower > 1000
            or not Fraction(219, 500) * haar_power_lower > 6
            or not Fraction(323, 1000) * haar_power_lower > 4
            or not sum(
                (Fraction(5**index, math.factorial(index)) for index in range(3)), Fraction()
            )
            > 10
            or any(not 27 * horizon > Fraction(1, 20**4) for horizon in requested_horizons)
            or not e1_lower > Fraction(1, 10**200) > Fraction(1, 50 * 10**200)
        ):
            raise ValueError("the exact all-endpoint DR1 threshold chain drifted")
        d4_lower = Fraction(self.MP3.D4_lower)
        residual_seed_lower = Fraction(self.MP3.residual_seed_at_delta_lower)
        linear_exponent_lower = Fraction(self.MP3.linear_exponent_lower)
        blowup_time_upper = Fraction(self.MP3.blowup_time_upper)
        expected_d4 = center_length_lower**4 * center_component_lower
        expected_exponent = (4 * expected_d4 - 1) * (persistence_time - delta)
        if (
            self.MP3.center_mode != self.DR1.center_mode
            or d4_lower != expected_d4
            or residual_seed_lower != frequency_lower**2 * e1_lower
            or linear_exponent_lower != expected_exponent
            or blowup_time_upper != persistence_time + Fraction(1, 3 * 10**200)
            or not residual_seed_lower > Fraction(1, 10**200)
            or not linear_exponent_lower > 4000
            or not 2**4000 > 10**400
            or not Fraction(1, 6 * 10**200) < Fraction(1, 2)
            or not blowup_time_upper < T3
        ):
            raise ValueError("the exact MP3 amplification or blow-up comparison drifted")
        return self


class ProvenanceLedger(FrozenModel):
    original_report_sha256: Digest
    original_replay_sha256: Digest
    original_review_sha256: Digest
    canonical_scratch_payload_sha256: Digest
    floating_trajectory_used: Literal[False]
    full_equation_claimed: Literal[False]

    @model_validator(mode="after")
    def preserves_independent_review_provenance(self) -> Self:
        if (
            self.original_report_sha256,
            self.original_replay_sha256,
            self.original_review_sha256,
            self.canonical_scratch_payload_sha256,
        ) != (
            ORIGINAL_REPORT_DIGEST,
            ORIGINAL_REPLAY_SOURCE_DIGEST,
            ORIGINAL_REVIEW_DIGEST,
            ORIGINAL_REPLAY_DIGEST,
        ):
            raise ValueError("the independently reviewed B132 provenance drifted")
        return self


class B132Certificate(FrozenModel):
    schema_version: Literal["b132-b125-c2-local-wiener-replay-v1"]
    sources: SourceLedger
    facts: B132Facts
    provenance: ProvenanceLedger
    canonical_digest: Digest
    theorem_classification: Literal["B125 c2 fails DR1 and MP3 with the explicit B128 constants"]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def reconstructs_digest_and_truth_boundary(self) -> Self:
        actual = hashlib.sha256(
            canonical_json(self.facts.model_dump(by_alias=True)).encode()
        ).hexdigest()
        if self.canonical_digest != actual or actual != PUBLIC_REPLAY_DIGEST:
            raise ValueError("the public B132 payload digest drifted")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the strict B132 truth boundary drifted")
        return self


NONCLAIMS: tuple[NonemptyText, ...] = (
    "no existence, nonexistence, regularity, singularity, or blow-up claim for Navier--Stokes",
    "no B95 endpoint A/D/R trace or global continuation theorem",
    "no no-go for another center, a higher vertical band, or sharper criteria",
    "no validated numerical trajectory and no transfer of the B131 center estimate",
    "no arbitrary-data or Clay Millennium claim",
)


def source_lock_digest(locks: tuple[SourceLock, ...]) -> Digest:
    digest = hashlib.sha256()
    for lock in locks:
        digest.update(lock.relative_path.encode())
        digest.update(b"\x00")
        digest.update(lock.sha256.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def build_sources() -> SourceLedger:
    verified = verify_sources()
    locks = tuple(SourceLock(relative_path=path, sha256=digest) for path, digest in verified)
    return SourceLedger(
        locks=locks,
        lock_count=len(locks),
        lock_digest=source_lock_digest(locks),
    )


@cache
def build_facts() -> B132Facts:
    launch = reconstruct_launch()
    launch_digest = field_digest(launch)
    if (
        len(launch) != 44
        or launch_digest != "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    ):
        raise ValueError(f"literal launch drift: {len(launch)} {launch_digest}")

    q0 = nonlinear(launch)
    if restrict_band(q0, 2, exterior=True):
        raise ValueError("g2(0) is no longer zero")
    c1 = field_add(laplacian(launch), restrict_band(q0, 2))
    g1 = restrict_band(linearized_nonlinear(launch, c1), 2, exterior=True)
    g1_digest = field_digest(g1)
    if (
        len(g1) != 160
        or g1_digest != "3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508"
    ):
        raise ValueError(f"g2'(0) drift: {len(g1)} {g1_digest}")

    derivative, witness_mode, component_index, part, signed_derivative = strongest_scalar(g1)
    expected_derivative = Fraction(
        30_889_936_520_125_956_292_726_796_700,
        3_979_371_285_238_477,
    )
    if (
        derivative,
        witness_mode,
        component_index,
        part,
        signed_derivative,
    ) != (expected_derivative, (6591, 2197, 3), 1, 0, expected_derivative):
        raise ValueError("the strongest exact g2'(0) scalar channel drifted")

    c_second_at_zero = field_add(
        laplacian(c1),
        restrict_band(linearized_nonlinear(launch, c1), 2),
    )
    g_second_at_zero = restrict_band(
        field_add(
            linearized_nonlinear(launch, c_second_at_zero),
            field_add(bilinear(c1, c1), bilinear(c1, c1)),
        ),
        2,
        exterior=True,
    )
    g2_digest = field_digest(g_second_at_zero)
    expected_g2_component = (
        Fraction(
            -2_981_996_780_994_818_140_606_369_664_322_573_000,
            3_979_371_285_238_477,
        ),
        Fraction(
            -503_333_496_465_815_717_648_812_394_928_425,
            3_979_371_285_238_477,
        ),
    )
    if (
        len(g_second_at_zero) != 2_952
        or g2_digest != "4cc35e203f0fa0dc9e997dea60b3c4c2a0efee88d6de0855e4f01035178b3908"
        or g_second_at_zero[witness_mode][component_index] != expected_g2_component
    ):
        raise ValueError("the exact g2''(0) launch jet drifted")

    w5_initial = wiener_upper(launch, 5)
    w5_cap = 2 * w5_initial
    tau5 = Fraction(1, 576 * w5_initial**2)
    p0 = w5_cap + w5_cap**2
    p1 = w5_cap + 2 * w5_cap**2
    p2 = w5_cap + 4 * w5_cap**2
    p3 = w5_cap + 8 * w5_cap**2
    c_second_0 = p2 + w5_cap * (p0 + p1)
    c_second_1 = p3 + w5_cap * (p0 + 2 * p1 + p2)
    g_second_cap = c_second_0 * w5_cap + 2 * p0 * p1 + w5_cap * c_second_1
    delta = min(tau5, derivative / (2 * g_second_cap))
    witness_length_lower = math.isqrt(mode_squared(witness_mode))
    e1_lower = Fraction(witness_length_lower) * derivative * delta**2 / 4
    if not delta < T3 or not e1_lower > Fraction(1, 10**200):
        raise ValueError("the exact local residual lower bound did not close")

    center_mode = (6591, -2197, 0)
    center_rate = mode_squared(center_mode)
    center_length_lower = math.isqrt(center_rate)
    center_length_upper = center_length_lower + 1
    center_component = abs(launch[center_mode][1][0])
    l2_upper = 868_277
    launch_l2_squared = field_l2_squared(launch)
    if launch_l2_squared >= l2_upper**2:
        raise ValueError("the exact launch L2 upper bound drifted")
    center_derivative_cap = center_rate * l2_upper + center_length_upper * l2_upper**2
    persistence_time = center_component / (2 * center_derivative_cap)
    center_component_lower = center_component / 2
    h1_center_lower = center_length_lower * center_component_lower
    i4_lower = persistence_time * h1_center_lower**4
    beta1_lower = Fraction(27 * 10**12, 4) * i4_lower
    if persistence_time >= T3 or beta1_lower <= 1000:
        raise ValueError("the exact DR1 center-growth lower bound did not close")

    d4_lower = center_length_lower**4 * center_component_lower
    mp_linear_rate_lower = 4 * d4_lower - 1
    residual_seed_lower = witness_length_lower**2 * e1_lower
    mp_linear_exponent_lower = mp_linear_rate_lower * (persistence_time - delta)
    mp_blowup_time_upper = persistence_time + Fraction(1, 3 * 10**200)
    if (
        delta >= persistence_time
        or residual_seed_lower <= Fraction(1, 10**200)
        or mp_linear_exponent_lower <= 4000
        or mp_blowup_time_upper >= T3
    ):
        raise ValueError("the exact MP3 amplification/blow-up bound did not close")

    payload: ModelPayload = {
        "schema": REPLAY_SCHEMA,
        "source_locks": PUBLIC_SOURCE_ROWS,
        "signs": {
            "projected_equation_nonlinearity": 1,
            "full_equation_residual_g2_factor": -1,
            "correction_equation_g2_factor": 1,
        },
        "launch": {"count": len(launch), "digest": launch_digest},
        "g2_at_zero_is_zero": True,
        "g2_prime": {
            "count": len(g1),
            "digest": g1_digest,
            "witness_mode": witness_mode,
            "component_index": component_index,
            "complex_part": part,
            "signed_derivative": fraction_text(signed_derivative),
        },
        "g2_second_launch_jet": {
            "count": len(g_second_at_zero),
            "digest": g2_digest,
            "witness_real": fraction_text(expected_g2_component[0]),
            "witness_imaginary": fraction_text(expected_g2_component[1]),
        },
        "local_g2_second_derivative": {
            "w5_initial_upper": fraction_text(w5_initial),
            "w5_cap": fraction_text(w5_cap),
            "tau5": fraction_text(tau5),
            "g2_second_scalar_cap": fraction_text(g_second_cap),
            "delta": fraction_text(delta),
            "E1_lower": fraction_text(e1_lower),
            "E1_lower_gt_10^-200": True,
        },
        "DR1": {
            "launch_l2_squared": fraction_text(launch_l2_squared),
            "launch_l2_integer_upper": l2_upper,
            "center_mode": center_mode,
            "center_derivative_cap": fraction_text(Fraction(center_derivative_cap)),
            "persistence_time": fraction_text(persistence_time),
            "center_component_lower": fraction_text(center_component_lower),
            "h1_center_lower": fraction_text(h1_center_lower),
            "I4_lower": fraction_text(i4_lower),
            "beta1_lower": fraction_text(beta1_lower),
            "beta1_lower_gt_1000": True,
            "classification_T3_T35_T4_T6": "RIGOROUS_FAIL",
        },
        "MP3": {
            "center_mode": center_mode,
            "D4_lower": fraction_text(d4_lower),
            "residual_seed_at_delta_lower": fraction_text(residual_seed_lower),
            "linear_exponent_lower": fraction_text(mp_linear_exponent_lower),
            "linear_exponent_lower_gt_4000": True,
            "blowup_time_upper": fraction_text(mp_blowup_time_upper),
            "classification_T3_T35_T4_T6": "RIGOROUS_FAIL",
        },
    }
    return B132Facts.model_validate(payload)


@cache
def build_certificate() -> B132Certificate:
    facts = build_facts()
    return B132Certificate(
        schema_version=REPLAY_SCHEMA,
        sources=build_sources(),
        facts=facts,
        provenance=ProvenanceLedger(
            original_report_sha256=ORIGINAL_REPORT_DIGEST,
            original_replay_sha256=ORIGINAL_REPLAY_SOURCE_DIGEST,
            original_review_sha256=ORIGINAL_REVIEW_DIGEST,
            canonical_scratch_payload_sha256=ORIGINAL_REPLAY_DIGEST,
            floating_trajectory_used=False,
            full_equation_claimed=False,
        ),
        canonical_digest=hashlib.sha256(
            canonical_json(facts.model_dump(by_alias=True)).encode()
        ).hexdigest(),
        theorem_classification="B125 c2 fails DR1 and MP3 with the explicit B128 constants",
        nonclaims=NONCLAIMS,
    )


def validate_mutated_facts(facts: B132Facts) -> None:
    certificate = build_certificate()
    payload: ModelPayload = certificate.model_dump(by_alias=True)
    payload["facts"] = facts.model_dump(by_alias=True)
    with pytest.raises(ValidationError):
        B132Certificate.model_validate(payload)


def code_fence_equation_labels(proof: str) -> tuple[int, ...]:
    in_code_fence = False
    labels: list[int] = []
    for line in proof.splitlines():
        if line.startswith("```"):
            in_code_fence = not in_code_fence
        elif in_code_fence:
            match = re.search(r"\s+\((\d+)\)\s*$", line)
            if match is not None:
                labels.append(int(match.group(1)))
    return tuple(labels)


def test_exact_certificate_reconstructs_independent_launch_and_comparisons() -> None:
    certificate = build_certificate()
    assert certificate.provenance.canonical_scratch_payload_sha256 == ORIGINAL_REPLAY_DIGEST
    assert certificate.canonical_digest == PUBLIC_REPLAY_DIGEST
    assert certificate.facts.DR1.classification_T3_T35_T4_T6 == "RIGOROUS_FAIL"
    assert certificate.facts.MP3.classification_T3_T35_T4_T6 == "RIGOROUS_FAIL"


def test_certificate_schema_roundtrip_and_frozen_boundary() -> None:
    certificate = build_certificate()
    assert (
        B132Certificate.model_validate_json(certificate.model_dump_json(by_alias=True))
        == certificate
    )
    assert B132Certificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError):
        B132Certificate.model_validate({**certificate.model_dump(), "unexpected": True})
    with pytest.raises(ValidationError):
        certificate.schema_version = REPLAY_SCHEMA  # type: ignore[misc]


def test_proof_lock_truth_boundary_and_unique_equation_labels() -> None:
    proof = (REPOSITORY_ROOT / SOURCE_LOCKS[0][0]).read_text()
    required_phrases = (
        "RIGOROUS FAIL",
        "This is a no-go only for these two sufficient criteria",
        "r_c=c_t-Delta c-Q(c,c)=-g_2",
        "No repository file was edited.",
    )
    assert all(phrase in proof for phrase in required_phrases[:-1])
    assert required_phrases[-1] not in proof
    labels = code_fence_equation_labels(proof)
    assert labels == tuple(range(1, 36))
    assert len(labels) == len(set(labels))


def test_mutation_residual_sign_is_rejected() -> None:
    facts = build_facts()
    signs = facts.signs.model_copy(update={"full_equation_residual_g2_factor": 1})
    validate_mutated_facts(facts.model_copy(update={"signs": signs}))


def test_mutation_literal_launch_oracle_is_rejected() -> None:
    facts = build_facts()
    rows = list(LAUNCH_ROWS)
    first_row = list(rows[0])
    first_row[0] += 1
    rows[0] = tuple(first_row)
    mutated_field = reconstruct_launch(tuple(rows))
    launch = facts.launch.model_copy(
        update={"count": len(mutated_field), "digest": field_digest(mutated_field)}
    )
    assert launch.digest != facts.launch.digest
    validate_mutated_facts(facts.model_copy(update={"launch": launch}))


def test_mutation_first_jet_witness_is_rejected() -> None:
    facts = build_facts()
    first_jet = facts.g2_prime.model_copy(update={"witness_mode": (6591, 2197, -3)})
    validate_mutated_facts(facts.model_copy(update={"g2_prime": first_jet}))


def test_mutation_dr1_comparison_is_rejected() -> None:
    facts = build_facts()
    dr1 = facts.DR1.model_copy(update={"beta1_lower": "1000/1"})
    validate_mutated_facts(facts.model_copy(update={"DR1": dr1}))


def test_mutation_mp3_comparison_is_rejected() -> None:
    facts = build_facts()
    mp3 = facts.MP3.model_copy(update={"blowup_time_upper": fraction_text(T3)})
    validate_mutated_facts(facts.model_copy(update={"MP3": mp3}))


def test_mutation_source_lock_is_rejected() -> None:
    certificate = build_certificate()
    first = certificate.sources.locks[0].model_copy(update={"sha256": "0" * 64})
    sources = certificate.sources.model_copy(
        update={"locks": (first, *certificate.sources.locks[1:])}
    )
    payload: ModelPayload = certificate.model_dump(by_alias=True)
    payload["sources"] = sources.model_dump()
    with pytest.raises(ValidationError):
        B132Certificate.model_validate(payload)


def test_mutation_canonical_digest_is_rejected() -> None:
    certificate = build_certificate()
    payload: ModelPayload = certificate.model_dump(by_alias=True)
    payload["canonical_digest"] = "0" * 64
    with pytest.raises(ValidationError):
        B132Certificate.model_validate(payload)
