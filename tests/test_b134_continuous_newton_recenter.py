from __future__ import annotations

import hashlib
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
type PositiveFraction = Annotated[Fraction, Field(gt=0)]
type SourceLockPair = tuple[NonemptyText, Digest]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
ZERO_MODE: Mode = (0, 0, 0)
ZERO_GAUSSIAN: Gaussian = (Fraction(), Fraction())
ZERO_VECTOR: ExactVector = (ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN)
NEGATIVE_IMAGINARY_UNIT: Gaussian = (Fraction(), Fraction(-1))

SCHEMA_VERSION: Literal["b134-continuous-newton-recenter-v1"] = "b134-continuous-newton-recenter-v1"
EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_G1_DIGEST: Digest = "3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508"
EXPECTED_QG1_DIGEST: Digest = "140707a25028e50b1b42161c859c17478f09316bd567ad60dd24b77f4d929d68"
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "30616b0ee5e47d58c1fd8afaa6599a464ec1db252845b16e4362c4a6160d1e0e"
)
CERTIFIED_B92_B93_HORIZON = Fraction(2_003, 1_920_000_000_000_000)
STRONGEST_NUMERATOR = int(
    "9155678508748808331867934466033099026411255319784356329053118164"
    "1341294424330013788042407515776000"
)
STRONGEST_DENOMINATOR = int("115284685662771379318040156014111653020358255479259086987470230684543")

SOURCE_LOCKS: tuple[SourceLockPair, ...] = (
    (
        "proofs/b134-continuous-newton-recenter.md",
        "4907dc0c5a500ea570739644ea53999825cea5349e896a99810dd6325c1a056b",
    ),
    (
        "research/b134-continuous-newton-recenter-review.md",
        "06bcfcf06c5572df4596b007bccf919ba8a5b1fd5e9953e6a8144f3fc3aab1d0",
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
    (
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "tests/test_b125_fixed_vertical_band_global_center.py",
        "b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577",
    ),
    (
        "proofs/b92-decreasing-radius-first-slab.md",
        "910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e",
    ),
    (
        "tests/test_b92_decreasing_radius_first_slab.py",
        "47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195",
    ),
    (
        "proofs/b93-positive-terminal-radius-two-slab.md",
        "c5669afd0861ec853449a2cef3eb38ef915d8d9180b17405291f5f5599d8064c",
    ),
    (
        "tests/test_b93_positive_terminal_radius_two_slab.py",
        "52f1e8cd5517444893e3ee9c3c688d9676b2386f4724d313423c17fb012b8477",
    ),
    (
        "research/b130-linearized-rigorous-integrator-audit.md",
        "21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943",
    ),
    (
        "research/b130-linearized-rigorous-integrator-audit-review.md",
        "900639094984e826737bec0bb6ad637ac580bc62d7b8315d81e8d7cf0caeec8c",
    ),
)

FROZEN_REVIEW_CHAIN: tuple[SourceLockPair, ...] = (
    (
        "b134_continuous_newton_recenter_scratch.md",
        "0e43bedb813669c5ffde3336691f403b5b48d8fe083ceea17ac3ef165c47d284",
    ),
    (
        "b134_continuous_newton_recenter_review.md",
        "b792f815c664a71bb8a5fb7122856fc347f337b4d506c02d378b66594b986d58",
    ),
    (
        "b134_continuous_newton_recenter_review_v2.md",
        "eea29c4c0ef39e34c6c878c82fd26e2670cdd7235452f7957e1d925091251cc2",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no bound on any correction size",
    "no common B56 right-inverse bound",
    "no Newton convergence for B56",
    "no full B56 solution through T3 T35 or T4",
    "no B95 entry or global continuation",
    "no arbitrary-data theorem",
    "no singularity or blowup statement",
    "no Clay Millennium solution",
)

# The certificate owns all 44 exact B56 rows so its algebra is independent of private tests.
LAUNCH_ROWS: tuple[tuple[int, ...], ...] = (
    (-35152, -4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1),
    (-35152, 4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1),
    (-30758, -17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 200, 9, 0, 1),
    (-17576, -30758, 0, 0, 1, 0, 1, 0, 1, 0, 1, 280, 9, 0, 1),
    (-17576, -2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1),
    (-17576, 2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1),
    (-15379, -8788, 0, 0, 1, 0, 1, 0, 1, 0, 1, 100, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (-13182, 4394, 0, -268034, 9, 0, 1, -268034, 3, 0, 1, 0, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (-8788, -15379, 0, 0, 1, 0, 1, 0, 1, 0, 1, 140, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (-6591, 2197, 0, -134017, 1, 0, 1, -402051, 1, 0, 1, 0, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (-4394, -35152, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, -640, 9),
    (-2197, -17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, -320, 1),
    (0, 0, -2, 2, 9, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1),
    (0, 0, -1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1),
    (0, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1),
    (0, 0, 2, 2, 9, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1),
    (2197, 17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 320, 1),
    (4394, 35152, 0, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 640, 9),
    (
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
    ),
    (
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
    ),
    (6591, -2197, 0, -134017, 1, 0, 1, -402051, 1, 0, 1, 0, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (8788, 15379, 0, 0, 1, 0, 1, 0, 1, 0, 1, 140, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (13182, -4394, 0, -268034, 9, 0, 1, -268034, 3, 0, 1, 0, 1, 0, 1),
    (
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
    ),
    (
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
    ),
    (15379, 8788, 0, 0, 1, 0, 1, 0, 1, 0, 1, 100, 1, 0, 1),
    (17576, -2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1),
    (17576, 2197, 0, 0, 1, 0, 1, 0, 1, 0, 1, 700, 1, 0, 1),
    (17576, 30758, 0, 0, 1, 0, 1, 0, 1, 0, 1, 280, 9, 0, 1),
    (30758, 17576, 0, 0, 1, 0, 1, 0, 1, 0, 1, 200, 9, 0, 1),
    (35152, -4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1),
    (35152, 4394, 0, 0, 1, 0, 1, 0, 1, 0, 1, 1400, 9, 0, 1),
)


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
    return (
        gaussian_add(left[0], right[0]),
        gaussian_add(left[1], right[1]),
        gaussian_add(left[2], right[2]),
    )


def vector_subtract(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        gaussian_subtract(left[0], right[0]),
        gaussian_subtract(left[1], right[1]),
        gaussian_subtract(left[2], right[2]),
    )


def vector_scale(value: ExactVector, scalar: Gaussian) -> ExactVector:
    return (
        gaussian_multiply(scalar, value[0]),
        gaussian_multiply(scalar, value[1]),
        gaussian_multiply(scalar, value[2]),
    )


def vector_dot(left: ExactVector, right: ExactVector) -> Gaussian:
    return gaussian_add(
        gaussian_add(
            gaussian_multiply(left[0], right[0]),
            gaussian_multiply(left[1], right[1]),
        ),
        gaussian_multiply(left[2], right[2]),
    )


def mode_vector(mode: Mode) -> ExactVector:
    return (
        (Fraction(mode[0]), Fraction()),
        (Fraction(mode[1]), Fraction()),
        (Fraction(mode[2]), Fraction()),
    )


def mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def mode_squared(mode: Mode) -> int:
    return mode[0] * mode[0] + mode[1] * mode[1] + mode[2] * mode[2]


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
    if mode == ZERO_MODE:
        return ZERO_VECTOR
    longitudinal = vector_dot(mode_vector(mode), value)
    denominator = mode_squared(mode)
    correction: ExactVector = (
        gaussian_scale(longitudinal, Fraction(mode[0], denominator)),
        gaussian_scale(longitudinal, Fraction(mode[1], denominator)),
        gaussian_scale(longitudinal, Fraction(mode[2], denominator)),
    )
    return vector_subtract(value, correction)


def convective_bilinear(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            output_mode = mode_add(left_mode, right_mode)
            directional_scalar = vector_dot(left_value, mode_vector(right_mode))
            factor = gaussian_multiply(NEGATIVE_IMAGINARY_UNIT, directional_scalar)
            projected = project_mode(output_mode, vector_scale(right_value, factor))
            if projected != ZERO_VECTOR:
                field_add_mode(result, output_mode, projected)
    return result


def nonlinear(field: ExactField) -> ExactField:
    return convective_bilinear(field, field)


def linearized_nonlinear(field: ExactField, direction: ExactField) -> ExactField:
    return field_add(
        convective_bilinear(field, direction),
        convective_bilinear(direction, field),
    )


def laplacian(field: ExactField) -> ExactField:
    return {
        mode: vector_scale(value, (Fraction(-mode_squared(mode)), Fraction()))
        for mode, value in field.items()
    }


def restrict_band(field: ExactField, band: int, *, exterior: bool = False) -> ExactField:
    return {mode: value for mode, value in field.items() if (abs(mode[2]) > band) == exterior}


def reconstruct_launch(rows: tuple[tuple[int, ...], ...] = LAUNCH_ROWS) -> ExactField:
    result: ExactField = {}
    for row in rows:
        if len(row) != 15:
            raise ValueError("every literal launch row must contain exactly fifteen integers")
        mode: Mode = row[0], row[1], row[2]
        result[mode] = (
            (Fraction(row[3], row[4]), Fraction(row[5], row[6])),
            (Fraction(row[7], row[8]), Fraction(row[9], row[10])),
            (Fraction(row[11], row[12]), Fraction(row[13], row[14])),
        )
    if len(result) != len(rows):
        raise ValueError("literal B56 launch rows contain a duplicate mode")
    return result


def field_digest(field: ExactField) -> Digest:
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


def field_grades(field: ExactField) -> tuple[int, ...]:
    return tuple(sorted({mode[2] for mode in field}))


def is_transverse(field: ExactField) -> bool:
    return all(
        vector_dot(mode_vector(mode), value) == ZERO_GAUSSIAN for mode, value in field.items()
    )


def is_hermitian(field: ExactField) -> bool:
    for mode, value in field.items():
        negative_mode: Mode = -mode[0], -mode[1], -mode[2]
        conjugate: ExactVector = (
            (value[0][0], -value[0][1]),
            (value[1][0], -value[1][1]),
            (value[2][0], -value[2][1]),
        )
        if field.get(negative_mode, ZERO_VECTOR) != conjugate:
            return False
    return True


def strongest_scalar(field: ExactField) -> tuple[Fraction, Mode, int, int, Fraction]:
    candidates: list[tuple[Fraction, Mode, int, int, Fraction]] = []
    for mode, vector in field.items():
        for component_index, component in enumerate(vector):
            for part_index, value in enumerate(component):
                if value:
                    candidates.append((abs(value), mode, component_index, part_index, value))
    return max(candidates, key=lambda row: (row[0], row[1], row[2], row[3]))


def sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_source_locks() -> tuple[SourceLockPair, ...]:
    verified: list[SourceLockPair] = []
    for relative_path, expected in SOURCE_LOCKS:
        actual = sha256(REPOSITORY_ROOT / relative_path)
        if actual != expected:
            raise ValueError(f"source hash drift for {relative_path}: {actual}")
        verified.append((relative_path, actual))
    return tuple(verified)


class FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class SourceLock(FrozenCertificateModel):
    relative_path: NonemptyText
    sha256: Digest


class SourceLedger(FrozenCertificateModel):
    locks: tuple[SourceLock, ...]
    frozen_review_chain: tuple[SourceLock, ...]
    no_temporary_runtime_dependency: Literal[True]
    no_private_test_import: Literal[True]

    @model_validator(mode="after")
    def freezes_reviewed_sources(self: Self) -> Self:
        locks = tuple((lock.relative_path, lock.sha256) for lock in self.locks)
        review_chain = tuple((lock.relative_path, lock.sha256) for lock in self.frozen_review_chain)
        if locks != SOURCE_LOCKS:
            raise ValueError("the permanent source-lock ledger drifted")
        if review_chain != FROZEN_REVIEW_CHAIN:
            raise ValueError("the frozen scratch/review provenance drifted")
        return self


class FieldOracle(FrozenCertificateModel):
    support_count: PositiveInteger
    grades: tuple[int, ...]
    digest: Digest
    mean_zero: bool
    transverse: bool
    hermitian: bool


class LaunchOracle(FieldOracle):
    projected_center_exterior_is_empty: bool


class StrongestOracle(FrozenCertificateModel):
    mode: Mode
    component_index: int
    complex_part: Literal["real", "imaginary"]
    numerator: PositiveInteger
    denominator: PositiveInteger
    value: PositiveFraction


class FieldLedger(FrozenCertificateModel):
    support_count: PositiveInteger
    grades: tuple[int, ...]
    digest: Digest
    mean_zero: Literal[True]
    transverse: Literal[True]
    hermitian: Literal[True]


class LaunchLedger(FieldLedger):
    support_count: Literal[44]
    grades: tuple[Literal[-2], Literal[-1], Literal[0], Literal[1], Literal[2]]
    digest: Literal["090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"]
    projected_center_exterior_is_empty: Literal[True]


class G1Ledger(FieldLedger):
    support_count: Literal[160]
    grades: tuple[Literal[-4], Literal[-3], Literal[3], Literal[4]]
    digest: Literal["3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508"]


class QG1Ledger(FieldLedger):
    support_count: Literal[6350]
    grades: tuple[
        Literal[-8],
        Literal[-7],
        Literal[-6],
        Literal[-1],
        Literal[0],
        Literal[1],
        Literal[6],
        Literal[7],
        Literal[8],
    ]
    digest: Literal["140707a25028e50b1b42161c859c17478f09316bd567ad60dd24b77f4d929d68"]


class StrongestCoefficient(FrozenCertificateModel):
    mode: tuple[Literal[6591], Literal[-6591], Literal[0]]
    component_index: Literal[1]
    complex_part: Literal["imaginary"]
    numerator: PositiveInteger
    denominator: PositiveInteger
    value: PositiveFraction

    @model_validator(mode="after")
    def reconstructs_exact_fraction(self: Self) -> Self:
        if self.numerator != STRONGEST_NUMERATOR:
            raise ValueError("the strongest Q(G1,G1) numerator drifted")
        if self.denominator != STRONGEST_DENOMINATOR:
            raise ValueError("the strongest Q(G1,G1) denominator drifted")
        if self.value != Fraction(self.numerator, self.denominator):
            raise ValueError("the strongest Q(G1,G1) coefficient drifted")
        return self


class ExactReplay(FrozenCertificateModel):
    launch: LaunchLedger
    g1: G1Ledger
    q_g1_g1: QG1Ledger
    strongest: StrongestCoefficient


class NewtonIdentityLedger(FrozenCertificateModel):
    center_residual_g2_factor: Literal[-1]
    first_correction_forcing_g2_factor: Literal[1]
    newton_equation: Literal["DF(v_n)h_n=-F(v_n)"]
    exact_expansion: Literal["F(v+h)=F(v)+DF(v)h-Q(h,h)"]
    updated_residual: Literal["F(v_n+h_n)=-Q(h_n,h_n)"]
    initial_residual_order: Literal[1]
    order_recurrence: Literal["q_(n+1)=2q_n+2"]
    order_closed_form: Literal["q_n=3*2^n-2"]
    residual_orders: tuple[Literal[1], Literal[4], Literal[10], Literal[22], Literal[46]]
    correction_orders: tuple[Literal[2], Literal[5], Literal[11], Literal[23], Literal[47]]
    first_corrected_residual_coefficient: Literal["-(1/4)Q(G_1,G_1)"]

    @model_validator(mode="after")
    def reconstructs_order_recurrence(self: Self) -> Self:
        residual_orders = tuple(3 * 2**index - 2 for index in range(5))
        correction_orders = tuple(order + 1 for order in residual_orders)
        if self.residual_orders != residual_orders:
            raise ValueError("the Newton residual-order recurrence drifted")
        if self.correction_orders != correction_orders:
            raise ValueError("the Newton correction-order recurrence drifted")
        return self


class ConditionalConvergenceLedger(FrozenCertificateModel):
    correction_space: Literal["Z"]
    correction_space_complete: Literal[True]
    correction_initial_trace: Literal[0]
    affine_space: Literal["A=v_0+Z"]
    affine_space_fixed_initial_datum: Literal[True]
    residual_map: Literal["F:A->Y"]
    residual_map_continuous: Literal[True]
    derivative_map: Literal["DF(v_n):Z->Y"]
    right_inverse_map: Literal["S_n:Y->Z"]
    right_inverse_identity: Literal["DF(v_n)S_n=I_Y"]
    right_inverse_bound: Literal["||S_n||_(Y->Z)<=R"]
    quadratic_bound: Literal["||Q_path(a,b)||_Y<=beta||a||_Z||b||_Z"]
    convergence_condition: Literal["theta=beta*R^2*epsilon_0<1"]
    residual_recurrence: Literal["epsilon_(n+1)<=beta*R^2*epsilon_n^2"]
    residual_bound: Literal["epsilon_n<=theta^(2^n)/(beta*R^2)"]
    correction_bound: Literal["||h_n||_Z<=R*epsilon_n"]
    convergence_in_affine_space: Literal[True]
    limit_has_same_initial_datum: Literal[True]
    derivative_loss_requires_smoothing_pair: Literal[True]
    common_b56_right_inverse_proved: Literal[False]


class ScopeLedger(FrozenCertificateModel):
    b92_b93_full_pde_horizon: PositiveFraction
    b134_extends_certified_horizon: Literal[False]
    b130_obligations_remain_conditional: Literal[True]
    b133_obligations_remain_open: Literal[True]
    b95_entry_proved: Literal[False]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def freezes_truth_boundary(self: Self) -> Self:
        if self.b92_b93_full_pde_horizon != CERTIFIED_B92_B93_HORIZON:
            raise ValueError("the certified B92-B93 full-PDE horizon drifted")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B134 nonclaim boundary drifted")
        return self


class CertificatePayload(FrozenCertificateModel):
    schema_version: Literal["b134-continuous-newton-recenter-v1"]
    sources: SourceLedger
    exact_replay: ExactReplay
    newton: NewtonIdentityLedger
    conditional_convergence: ConditionalConvergenceLedger
    scope: ScopeLedger

    @model_validator(mode="after")
    def reconstructs_exact_replay(self: Self) -> Self:
        if self.exact_replay != exact_replay():
            raise ValueError("the exact independent B134 replay drifted")
        return self


class B134Certificate(FrozenCertificateModel):
    payload: CertificatePayload
    mathematical_digest: Digest

    @model_validator(mode="after")
    def freezes_mathematical_payload(self: Self) -> Self:
        actual = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if actual != self.mathematical_digest:
            raise ValueError("the serialized mathematical payload digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B134 mathematical payload drifted")
        return self


@cache
def exact_replay() -> ExactReplay:
    launch = reconstruct_launch()
    launch_digest = field_digest(launch)
    q0 = nonlinear(launch)
    projected_center_exterior_is_empty = not restrict_band(q0, 2, exterior=True)
    c1 = field_add(laplacian(launch), restrict_band(q0, 2))
    g1 = restrict_band(linearized_nonlinear(launch, c1), 2, exterior=True)
    q_g1_g1 = nonlinear(g1)
    strongest = strongest_scalar(q_g1_g1)
    absolute_value, mode, component_index, part_index, signed_value = strongest

    if launch_digest != EXPECTED_LAUNCH_DIGEST:
        raise ValueError(f"literal B56 launch digest drift: {launch_digest}")
    if field_digest(g1) != EXPECTED_G1_DIGEST:
        raise ValueError("the exact G1 digest drifted")
    if field_digest(q_g1_g1) != EXPECTED_QG1_DIGEST:
        raise ValueError("the exact Q(G1,G1) digest drifted")
    if signed_value != absolute_value:
        raise ValueError("the deterministic strongest coefficient is not positive")

    launch_oracle = LaunchOracle(
        support_count=len(launch),
        grades=field_grades(launch),
        digest=launch_digest,
        mean_zero=launch.get(ZERO_MODE, ZERO_VECTOR) == ZERO_VECTOR,
        transverse=is_transverse(launch),
        hermitian=is_hermitian(launch),
        projected_center_exterior_is_empty=projected_center_exterior_is_empty,
    )
    g1_oracle = FieldOracle(
        support_count=len(g1),
        grades=field_grades(g1),
        digest=field_digest(g1),
        mean_zero=g1.get(ZERO_MODE, ZERO_VECTOR) == ZERO_VECTOR,
        transverse=is_transverse(g1),
        hermitian=is_hermitian(g1),
    )
    q_g1_g1_oracle = FieldOracle(
        support_count=len(q_g1_g1),
        grades=field_grades(q_g1_g1),
        digest=field_digest(q_g1_g1),
        mean_zero=q_g1_g1.get(ZERO_MODE, ZERO_VECTOR) == ZERO_VECTOR,
        transverse=is_transverse(q_g1_g1),
        hermitian=is_hermitian(q_g1_g1),
    )
    strongest_oracle = StrongestOracle(
        mode=mode,
        component_index=component_index,
        complex_part="imaginary" if part_index == 1 else "real",
        numerator=signed_value.numerator,
        denominator=signed_value.denominator,
        value=signed_value,
    )
    expected_strongest = StrongestOracle(
        mode=(6591, -6591, 0),
        component_index=1,
        complex_part="imaginary",
        numerator=STRONGEST_NUMERATOR,
        denominator=STRONGEST_DENOMINATOR,
        value=Fraction(STRONGEST_NUMERATOR, STRONGEST_DENOMINATOR),
    )
    if strongest_oracle != expected_strongest:
        raise ValueError("the exact deterministic strongest coefficient drifted")
    return ExactReplay(
        launch=LaunchLedger.model_validate(launch_oracle.model_dump(), strict=True),
        g1=G1Ledger.model_validate(g1_oracle.model_dump(), strict=True),
        q_g1_g1=QG1Ledger.model_validate(q_g1_g1_oracle.model_dump(), strict=True),
        strongest=StrongestCoefficient(
            mode=(6591, -6591, 0),
            component_index=1,
            complex_part="imaginary",
            numerator=STRONGEST_NUMERATOR,
            denominator=STRONGEST_DENOMINATOR,
            value=Fraction(STRONGEST_NUMERATOR, STRONGEST_DENOMINATOR),
        ),
    )


def certificate_payload() -> CertificatePayload:
    verified_sources = verify_source_locks()
    return CertificatePayload(
        schema_version=SCHEMA_VERSION,
        sources=SourceLedger(
            locks=tuple(
                SourceLock(relative_path=relative_path, sha256=digest)
                for relative_path, digest in verified_sources
            ),
            frozen_review_chain=tuple(
                SourceLock(relative_path=relative_path, sha256=digest)
                for relative_path, digest in FROZEN_REVIEW_CHAIN
            ),
            no_temporary_runtime_dependency=True,
            no_private_test_import=True,
        ),
        exact_replay=exact_replay(),
        newton=NewtonIdentityLedger(
            center_residual_g2_factor=-1,
            first_correction_forcing_g2_factor=1,
            newton_equation="DF(v_n)h_n=-F(v_n)",
            exact_expansion="F(v+h)=F(v)+DF(v)h-Q(h,h)",
            updated_residual="F(v_n+h_n)=-Q(h_n,h_n)",
            initial_residual_order=1,
            order_recurrence="q_(n+1)=2q_n+2",
            order_closed_form="q_n=3*2^n-2",
            residual_orders=(1, 4, 10, 22, 46),
            correction_orders=(2, 5, 11, 23, 47),
            first_corrected_residual_coefficient="-(1/4)Q(G_1,G_1)",
        ),
        conditional_convergence=ConditionalConvergenceLedger(
            correction_space="Z",
            correction_space_complete=True,
            correction_initial_trace=0,
            affine_space="A=v_0+Z",
            affine_space_fixed_initial_datum=True,
            residual_map="F:A->Y",
            residual_map_continuous=True,
            derivative_map="DF(v_n):Z->Y",
            right_inverse_map="S_n:Y->Z",
            right_inverse_identity="DF(v_n)S_n=I_Y",
            right_inverse_bound="||S_n||_(Y->Z)<=R",
            quadratic_bound="||Q_path(a,b)||_Y<=beta||a||_Z||b||_Z",
            convergence_condition="theta=beta*R^2*epsilon_0<1",
            residual_recurrence="epsilon_(n+1)<=beta*R^2*epsilon_n^2",
            residual_bound="epsilon_n<=theta^(2^n)/(beta*R^2)",
            correction_bound="||h_n||_Z<=R*epsilon_n",
            convergence_in_affine_space=True,
            limit_has_same_initial_datum=True,
            derivative_loss_requires_smoothing_pair=True,
            common_b56_right_inverse_proved=False,
        ),
        scope=ScopeLedger(
            b92_b93_full_pde_horizon=CERTIFIED_B92_B93_HORIZON,
            b134_extends_certified_horizon=False,
            b130_obligations_remain_conditional=True,
            b133_obligations_remain_open=True,
            b95_entry_proved=False,
            nonclaims=NONCLAIMS,
        ),
    )


def build_certificate() -> B134Certificate:
    payload = certificate_payload()
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B134Certificate(payload=payload, mathematical_digest=digest)


def validate_mutated_payload(payload: CertificatePayload) -> None:
    with pytest.raises(ValidationError):
        CertificatePayload.model_validate_json(payload.model_dump_json(), strict=True)


def test_exact_replay_and_typed_certificate_close_b134() -> None:
    certificate = build_certificate()
    replay = certificate.payload.exact_replay

    assert replay.launch.support_count == 44
    assert replay.g1.support_count == 160
    assert replay.g1.grades == (-4, -3, 3, 4)
    assert replay.q_g1_g1.support_count == 6_350
    assert replay.q_g1_g1.grades == (-8, -7, -6, -1, 0, 1, 6, 7, 8)
    assert replay.q_g1_g1.mean_zero is True
    assert replay.strongest.value == Fraction(STRONGEST_NUMERATOR, STRONGEST_DENOMINATOR)
    assert certificate.payload.scope.b92_b93_full_pde_horizon == CERTIFIED_B92_B93_HORIZON
    assert certificate.payload.scope.b134_extends_certified_horizon is False


def test_pydantic_v2_rebuild_schema_and_json_round_trip_are_exact() -> None:
    models = (
        SourceLock,
        SourceLedger,
        FieldOracle,
        LaunchOracle,
        StrongestOracle,
        FieldLedger,
        LaunchLedger,
        G1Ledger,
        QG1Ledger,
        StrongestCoefficient,
        ExactReplay,
        NewtonIdentityLedger,
        ConditionalConvergenceLedger,
        ScopeLedger,
        CertificatePayload,
        B134Certificate,
    )
    assert all(model.model_rebuild(force=True) is True for model in models)

    certificate = build_certificate()
    rebuilt = B134Certificate.model_validate_json(certificate.model_dump_json(), strict=True)
    assert rebuilt == certificate
    schema = B134Certificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["payload", "mathematical_digest"]


def test_certificate_rejects_mutations_fail_closed() -> None:
    payload = certificate_payload()
    replay = payload.exact_replay
    newton = payload.newton
    convergence = payload.conditional_convergence
    scope = payload.scope

    mutations = (
        payload.model_copy(
            update={"newton": newton.model_copy(update={"center_residual_g2_factor": 1})}
        ),
        payload.model_copy(
            update={"newton": newton.model_copy(update={"residual_orders": (1, 4, 9, 22, 46)})}
        ),
        payload.model_copy(
            update={
                "conditional_convergence": convergence.model_copy(update={"correction_space": "A"})
            }
        ),
        payload.model_copy(
            update={
                "conditional_convergence": convergence.model_copy(
                    update={"right_inverse_map": "S_n:Y->A"}
                )
            }
        ),
        payload.model_copy(
            update={
                "exact_replay": replay.model_copy(
                    update={"g1": replay.g1.model_copy(update={"support_count": 159})}
                )
            }
        ),
        payload.model_copy(
            update={
                "exact_replay": replay.model_copy(
                    update={"q_g1_g1": replay.q_g1_g1.model_copy(update={"mean_zero": False})}
                )
            }
        ),
        payload.model_copy(
            update={
                "exact_replay": replay.model_copy(
                    update={
                        "strongest": replay.strongest.model_copy(
                            update={"numerator": STRONGEST_NUMERATOR + 1}
                        )
                    }
                )
            }
        ),
        payload.model_copy(
            update={
                "sources": payload.sources.model_copy(update={"locks": payload.sources.locks[:-1]})
            }
        ),
        payload.model_copy(
            update={
                "scope": scope.model_copy(
                    update={"b92_b93_full_pde_horizon": CERTIFIED_B92_B93_HORIZON + 1}
                )
            }
        ),
        payload.model_copy(
            update={"scope": scope.model_copy(update={"nonclaims": NONCLAIMS[:-1]})}
        ),
    )
    for mutation in mutations:
        validate_mutated_payload(mutation)

    with pytest.raises(ValidationError):
        B134Certificate.model_validate(
            {"payload": payload, "mathematical_digest": "f" * 64},
            strict=True,
        )

    with pytest.raises(ValidationError) as exc_info:
        B134Certificate.model_validate(
            {
                "payload": payload,
                "mathematical_digest": EXPECTED_MATHEMATICAL_DIGEST,
                "unexpected": True,
            },
            strict=True,
        )
    assert exc_info.value.errors(include_input=False)[0]["type"] == "extra_forbidden"


def test_source_locks_are_current_and_no_temporary_or_private_import_is_used() -> None:
    assert verify_source_locks() == SOURCE_LOCKS
    source = Path(__file__).read_text(encoding="utf-8")
    assert ("import " + "test_") not in source
    assert ("/" + "tmp/") not in source
