from __future__ import annotations

import hashlib
import sys
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import get_args

import pytest

type Rational = Fraction
type Digest = str
type DirectedCenter = tuple[Decimal, Decimal, Decimal, Decimal, Decimal]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))

import test_b96_first_picard_entry_frontier as b96  # noqa: E402

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b106-intermediate-handoff-frontier.md",
        "22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea",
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
        "proofs/b92-decreasing-radius-first-slab.md",
        "910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e",
    ),
    (
        "tests/test_b92_decreasing_radius_first_slab.py",
        "47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195",
    ),
    (
        "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        "tests/test_b95_lattice_shear_wiener_basin.py",
        "7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04",
    ),
    (
        "research/b95-final-certificate-review.md",
        "014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8",
    ),
    (
        "proofs/b96-first-picard-entry-frontier.md",
        "c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4",
    ),
    (
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        "research/b96-final-certificate-review.md",
        "d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a",
    ),
)

T35 = Fraction(7, 20_000_000)
T4 = Fraction(1, 2_500_000)
A_CAP = Fraction(22, 9)
D_CAP = Fraction(26, 9)
QUADRATIC_COEFFICIENT = Fraction(6_429, 1_162_213)

T35_VALUES: DirectedCenter = (
    Decimal(
        "2.44444312222433583093800622646460423405052048996665327602278935687039843584409823946304911"
    ),
    Decimal(
        "2.88888694444854916189030411834535438897082754030682575559343647513438778831808919418366925"
    ),
    Decimal(
        "0.0780760838545007057848208129158983249324637567757874229937989548137774527067353039686122248"
    ),
    Decimal(
        "0.437223388239452511099944751799375528671247296934964365305315466981821421614147719002567927"
    ),
    Decimal(
        "0.515299472093953216884765564715273853603711053710751788299114421795598874320883022971180152"
    ),
)
T4_VALUES: DirectedCenter = (
    Decimal(
        "2.44444293333561777496415026275445462324995273084151481576497823243230161129024441981056906"
    ),
    Decimal(
        "2.88888666667107554994963385670890941716656075057256867911649614884908288260165496230825740"
    ),
    Decimal(
        "0.00698859325762752573594642169995246912583006302208183074318960147423359581169608459705377364"
    ),
    Decimal(
        "0.130785098720195211852560447057681846264868010537485220465738716598673038128160545373554741"
    ),
    Decimal(
        "0.137773691977822737588506868757634315390698073559567051208928318072906633939856629970608515"
    ),
)


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _directed_center(time: Rational) -> DirectedCenter:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    if any(mode[:2] == (0, 0) for mode, _ in groups):
        raise AssertionError("D1 acquired a shear row")
    heat_a, heat_d, heat_r = b96._heat_adr_up(launch, time)
    d1_r = b96._d1_r_up(groups, time)
    center_r = b96._add_up(heat_r, d1_r)
    return heat_a, heat_d, heat_r, d1_r, center_r


def _center_digest(time: Rational, values: DirectedCenter, r_cap: Rational) -> Digest:
    heat_a, heat_d, heat_r, d1_r, center_r = values
    payload = "|".join(
        (
            f"t={time.numerator}/{time.denominator}",
            f"heat_A_up={heat_a}",
            f"heat_D_up={heat_d}",
            f"heat_R_up={heat_r}",
            f"D1_R_up={d1_r}",
            f"center_R_up={center_r}",
            f"caps=22/9,26/9,{r_cap.numerator}/{r_cap.denominator}",
        )
    )
    return hashlib.sha256(payload.encode()).hexdigest()


def _b95_gate(
    a_value: Rational, d_value: Rational, r_value: Rational, c_value: Rational
) -> Rational:
    return (
        c_value
        + (a_value + r_value + r_value**2 / (23 * c_value)) / 23
        + 2 * (d_value + 4 * r_value**2 / c_value) / 2_197
    )


def _collected_b95_gate(
    a_value: Rational,
    d_value: Rational,
    r_value: Rational,
    c_value: Rational,
) -> Rational:
    return (
        c_value
        + (a_value + r_value) / 23
        + 2 * d_value / 2_197
        + QUADRATIC_COEFFICIENT * r_value**2 / c_value
    )


def _formal_c7_pair(time: Rational) -> Rational:
    coefficient = Fraction(b96.EXPECTED_C7_COEFFICIENT[2][0])
    return 2 * coefficient * time**7


def test_frozen_b106_proof_b96_and_upstream_sources_reconstruct() -> None:
    assert all(
        _sha256(REPOSITORY_ROOT / relative) == expected for relative, expected in SOURCE_LOCKS
    )
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    assert len(launch) == 44
    assert b96._field_digest(launch) == b96.LAUNCH_FIELD_DIGEST
    assert len(groups) == 630
    assert b96._rate_group_digest(groups) == b96.RATE_GROUP_DIGEST
    assert all(mode[:2] != (0, 0) for mode, _ in groups)


@pytest.mark.parametrize(
    ("time", "expected", "r_cap", "expected_digest"),
    (
        (
            T35,
            T35_VALUES,
            Fraction(13, 25),
            "8c5e896b823f08512904328cd78d018421337205d5d56dedc305ca81c99db146",
        ),
        (
            T4,
            T4_VALUES,
            Fraction(7, 50),
            "12fcb9f7b77b232fd2b00cc75db89f12596fae58f6f0374557298a64ad5fab10",
        ),
    ),
)
def test_directed_intermediate_center_closes_strict_caps(
    time: Rational,
    expected: DirectedCenter,
    r_cap: Rational,
    expected_digest: Digest,
) -> None:
    observed = _directed_center(time)
    assert observed == expected
    heat_a, heat_d, heat_r, d1_r, center_r = observed
    assert center_r == b96._add_up(heat_r, d1_r)
    with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
        default_decimal_sum = heat_r + d1_r
    assert default_decimal_sum != center_r
    assert Fraction(heat_a) < A_CAP
    assert Fraction(heat_d) < D_CAP
    assert Fraction(center_r) < r_cap
    assert _center_digest(time, observed, r_cap) == expected_digest


@pytest.mark.parametrize(
    (
        "center_r_cap",
        "error_a_cap",
        "error_d_cap",
        "error_r_cap",
        "c_value",
        "full_corner",
        "gate_left",
        "strict_margin",
    ),
    (
        (
            Fraction(13, 25),
            Fraction(3),
            Fraction(10),
            Fraction(13, 4),
            Fraction(3, 10),
            (Fraction(49, 9), Fraction(116, 9), Fraction(377, 100)),
            Fraction(3_397_493_651, 3_486_639_000),
            Fraction(89_145_349, 3_486_639_000),
        ),
        (
            Fraction(13, 25),
            Fraction(1, 2),
            Fraction(1),
            Fraction(15, 4),
            Fraction(1, 3),
            (Fraction(53, 18), Fraction(35, 9), Fraction(427, 100)),
            Fraction(11_077_298_123, 11_622_130_000),
            Fraction(544_831_877, 11_622_130_000),
        ),
        (
            Fraction(7, 50),
            Fraction(3),
            Fraction(10),
            Fraction(7, 2),
            Fraction(3, 10),
            (Fraction(49, 9), Fraction(116, 9), Fraction(91, 25)),
            Fraction(828_964_001, 871_659_750),
            Fraction(42_695_749, 871_659_750),
        ),
        (
            Fraction(7, 50),
            Fraction(1, 2),
            Fraction(1),
            Fraction(17, 4),
            Fraction(1, 3),
            (Fraction(53, 18), Fraction(35, 9), Fraction(439, 100)),
            Fraction(11_338_365_827, 11_622_130_000),
            Fraction(283_764_173, 11_622_130_000),
        ),
    ),
)
def test_exact_conditional_b95_gate_margins(
    center_r_cap: Rational,
    error_a_cap: Rational,
    error_d_cap: Rational,
    error_r_cap: Rational,
    c_value: Rational,
    full_corner: tuple[Rational, Rational, Rational],
    gate_left: Rational,
    strict_margin: Rational,
) -> None:
    reconstructed_corner = (
        A_CAP + error_a_cap,
        D_CAP + error_d_cap,
        center_r_cap + error_r_cap,
    )
    assert reconstructed_corner == full_corner
    assert Fraction(0) < c_value < Fraction(1)
    assert _b95_gate(*reconstructed_corner, c_value) == gate_left
    assert _collected_b95_gate(*reconstructed_corner, c_value) == gate_left
    assert 1 - gate_left == strict_margin > 0


def test_b95_c_dependent_quadratic_coefficient_is_exact() -> None:
    reconstructed = Fraction(1, 23**2) + Fraction(8, 2_197)
    assert reconstructed == QUADRATIC_COEFFICIENT
    assert _b95_gate(
        Fraction(49, 9), Fraction(116, 9), Fraction(19, 5), Fraction(3, 10)
    ) == _collected_b95_gate(
        Fraction(49, 9),
        Fraction(116, 9),
        Fraction(19, 5),
        Fraction(3, 10),
    )


@pytest.mark.parametrize(
    (
        "center_r_cap",
        "error_a_cap",
        "error_d_cap",
        "error_r_cap",
        "full_corner",
        "c_value",
        "strict_margin",
    ),
    (
        (
            Fraction(13, 25),
            Fraction(3),
            Fraction(10),
            Fraction(82, 25),
            (Fraction(49, 9), Fraction(116, 9), Fraction(19, 5)),
            Fraction(3, 10),
            Fraction(699_973, 34_866_390),
        ),
        (
            Fraction(7, 50),
            Fraction(3),
            Fraction(10),
            Fraction(183, 50),
            (Fraction(49, 9), Fraction(116, 9), Fraction(19, 5)),
            Fraction(3, 10),
            Fraction(699_973, 34_866_390),
        ),
        (
            Fraction(13, 25),
            Fraction(1, 2),
            Fraction(1),
            Fraction(97, 25),
            (Fraction(53, 18), Fraction(35, 9), Fraction(22, 5)),
            Fraction(1, 3),
            Fraction(1_308_789, 58_110_650),
        ),
        (
            Fraction(7, 50),
            Fraction(1, 2),
            Fraction(1),
            Fraction(213, 50),
            (Fraction(53, 18), Fraction(35, 9), Fraction(22, 5)),
            Fraction(1, 3),
            Fraction(1_308_789, 58_110_650),
        ),
    ),
)
def test_balanced_conditional_boxes_are_strictly_wider_in_remainder(
    center_r_cap: Rational,
    error_a_cap: Rational,
    error_d_cap: Rational,
    error_r_cap: Rational,
    full_corner: tuple[Rational, Rational, Rational],
    c_value: Rational,
    strict_margin: Rational,
) -> None:
    reconstructed_corner = (
        A_CAP + error_a_cap,
        D_CAP + error_d_cap,
        center_r_cap + error_r_cap,
    )
    assert reconstructed_corner == full_corner
    gate_left = _collected_b95_gate(*full_corner, c_value)
    assert 1 - gate_left == strict_margin > 0
    original_error_caps = {
        (Fraction(13, 25), Fraction(3), Fraction(10)): Fraction(13, 4),
        (Fraction(13, 25), Fraction(1, 2), Fraction(1)): Fraction(15, 4),
        (Fraction(7, 50), Fraction(3), Fraction(10)): Fraction(7, 2),
        (Fraction(7, 50), Fraction(1, 2), Fraction(1)): Fraction(17, 4),
    }
    assert error_r_cap > original_error_caps[(center_r_cap, error_a_cap, error_d_cap)]


@pytest.mark.parametrize(
    ("full_corner", "c_value", "strict_margin"),
    (
        (
            (Fraction(49, 9), Fraction(116, 9), Fraction(39, 10)),
            Fraction(29, 100),
            Fraction(18_798_071, 10_111_253_100),
        ),
        (
            (Fraction(53, 18), Fraction(35, 9), Fraction(9, 2)),
            Fraction(1, 3),
            Fraction(15_829, 4_648_852),
        ),
    ),
)
def test_optional_near_frontier_round_boxes_remain_strict(
    full_corner: tuple[Rational, Rational, Rational],
    c_value: Rational,
    strict_margin: Rational,
) -> None:
    gate_left = _collected_b95_gate(*full_corner, c_value)
    assert Fraction(0) < c_value < Fraction(1)
    assert 1 - gate_left == strict_margin > 0


@pytest.mark.parametrize(
    ("time", "expected_digest"),
    (
        (T35, "8967cb0b023cc72cacafc0d8888a16a9d0c293c7ad879bea1a5a0e5f9925d77f"),
        (T4, "1017e238c8ef0688c170307bd7fe573d11f76b86527f8a7c486fcb134594ff45"),
    ),
)
def test_c7_primitive_pair_is_formal_diagnostic_only(
    time: Rational, expected_digest: Digest
) -> None:
    formal_pair = _formal_c7_pair(time)
    encoded = f"{formal_pair.numerator}/{formal_pair.denominator}".encode()
    assert hashlib.sha256(encoded).hexdigest() == expected_digest
    assert (
        "formal Taylor coefficients are not trajectory bounds and have no certified remainder"
        in b96.NONCLAIMS
    )
    annotation = b96.TruthBoundaryLedger.model_fields[
        "taylor_convergence_or_remainder_proved"
    ].annotation
    assert get_args(annotation) == (False,)
