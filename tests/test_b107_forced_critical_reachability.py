from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))

import test_b56_attenuated_two_scale_launch as b56  # noqa: E402
import test_b96_first_picard_entry_frontier as b96  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402
import test_moving_normal_residual_sign_obstruction as moving  # noqa: E402

type Digest = str
type Rational = Fraction
type Mode = exact.Mode
type ExactField = exact.ExactField
type CriticalRecord = tuple[Mode, int]
type KrylovChain = tuple[ExactField, ExactField, ExactField, ExactField]

SOURCE_LOCKS: dict[Path, Digest] = {
    REPOSITORY_ROOT / "proofs/b107-forced-critical-reachability.md": (
        "dbf03b75ebc6f1c11b46fd68419421c68002ed3224ced536840f1ce156d03e4f"
    ),
    REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py": (
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
    ),
    REPOSITORY_ROOT / "tests/test_finite_support_clean_edge_obstruction.py": (
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346"
    ),
    REPOSITORY_ROOT / "proofs/b96-first-picard-entry-frontier.md": (
        "c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4"
    ),
    REPOSITORY_ROOT / "tests/test_b96_first_picard_entry_frontier.py": (
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b"
    ),
    REPOSITORY_ROOT / "research/b85-one-hop-closure-spectral-frontier.md": (
        "4a0dd59025b4076fd5993c85972ca2542b12e24141a59d33bc75f25d2c957b0d"
    ),
    REPOSITORY_ROOT / "research/b87-independent-dynamical-route-audit.md": (
        "039de5cfbbe82525c3b8966fdb9a0785a4eabdd526bed51862aacce089ee49a8"
    ),
}

SUPPORT_COUNTS = (160, 3_156, 35_962, 263_050)
FIELD_DIGESTS: tuple[Digest, ...] = (
    "7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2",
    "664b88314d6d039a0b5e43de6fc85c2305a7f3447d97e86c2eb6aaa59f173ae7",
    "d4e75eee708f687cb428436d9b9c502dadd77716de8d409ae7f8bbd5af56d55c",
    "9f31e9a2596fde0f77169548f1c2e5604b6b1f5b84c32b4e37e4238f4ee41199",
)
CRITICAL_RECORDS: tuple[CriticalRecord, ...] = (
    ((6841, -7022, -4), 1),
    ((6841, -7022, 4), 1),
    ((250, -4825, -4), 0),
    ((250, -4825, 4), 0),
)
DEPTH_THREE_COORDINATE_DIGESTS: tuple[Digest, ...] = (
    "8a2ccb2b0fc4c00807186ea78ddc6d1069259b9f637a795e897fc5cf74cec02f",
    "49b6b26f4701f2c025cfbb48737547a2ba585f5cef1a70c374d89b29497a1733",
    "13e9af3e458eb8018e89559cada7a35b4d10307f325cad950a683b1eb9144104",
    "4fb8e12b1e3d17e6e04cc9aa095fe1724f8a48b6079d60918e9e10afe737a394",
)


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _scale(field: ExactField, scalar: Rational) -> ExactField:
    return moving._scale(field, scalar)


def _apply(launch: ExactField, field: ExactField) -> ExactField:
    return moving._add(
        exact._linearized_nonlinear(launch, field),
        _scale(moving._lambda(field), Fraction(-1)),
    )


@cache
def _chain() -> KrylovChain:
    launch = b56._composite(b56.AMPLITUDE)
    planar = {mode: value for mode, value in launch.items() if mode[2] == 0}
    shear = {mode: value for mode, value in launch.items() if mode[:2] == (0, 0)}
    forcing = exact._linearized_nonlinear(planar, shear)
    first = _apply(launch, forcing)
    second = _apply(launch, first)
    third = _apply(launch, second)
    return forcing, first, second, third


def _critical_coordinate(field: ExactField, record: CriticalRecord) -> Rational:
    mode, phase = record
    basis = exact._integer_transverse_basis(mode)[1]
    norm_squared = exact._vector_dot(basis, basis)[0]
    coordinate = exact._gaussian_scale(
        exact._vector_dot(basis, field.get(mode, exact.ZERO_VECTOR)),
        Fraction(1, norm_squared),
    )
    return coordinate[phase]


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def test_b107_proof_and_source_locks() -> None:
    assert {path: _sha256(path) for path in SOURCE_LOCKS} == SOURCE_LOCKS


def test_b107_exact_full_launch_krylov_chain() -> None:
    chain = _chain()
    assert tuple(map(len, chain)) == SUPPORT_COUNTS
    observed = tuple(b96._field_digest(field) for field in chain)
    assert observed == FIELD_DIGESTS


@pytest.mark.parametrize("record", CRITICAL_RECORDS)
def test_b107_b85_dominant_axis_first_appears_at_depth_three(
    record: CriticalRecord,
) -> None:
    forcing, first, second, third = _chain()
    assert _critical_coordinate(forcing, record) == 0
    assert _critical_coordinate(first, record) == 0
    assert _critical_coordinate(second, record) == 0
    coordinate = _critical_coordinate(third, record)
    assert coordinate != 0
    observed = _fraction_digest(coordinate)
    assert observed == DEPTH_THREE_COORDINATE_DIGESTS[CRITICAL_RECORDS.index(record)]
