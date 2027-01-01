from __future__ import annotations

from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Literal

import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_weighted_normal_residual_monomial_obstruction as weighted

from ns_persistence.lattice import integer_lattice_rank

type WitnessName = Literal[
    "exclude_nonnegative_1",
    "exclude_nonnegative_2",
    "exclude_nonnegative_3",
    "exclude_nonpositive_1",
    "exclude_nonpositive_2",
    "exclude_nonpositive_3",
]
type RawComplex = tuple[int, int]
type RawVector = tuple[RawComplex, RawComplex, RawComplex]
type RawMode = tuple[exact.Mode, RawVector]
type ReducedRates = tuple[Fraction, Fraction, Fraction]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "arbitrary-local-weight-common-fiber-obstruction.md"
)

EXCLUDE_NONNEGATIVE: tuple[WitnessName, ...] = (
    "exclude_nonnegative_1",
    "exclude_nonnegative_2",
    "exclude_nonnegative_3",
)
EXCLUDE_NONPOSITIVE: tuple[WitnessName, ...] = (
    "exclude_nonpositive_1",
    "exclude_nonpositive_2",
    "exclude_nonpositive_3",
)

WITNESSES: dict[WitnessName, tuple[RawMode, ...]] = {
    "exclude_nonnegative_1": (
        ((0, 0, 1), ((-1, -1), (-1, 2), (0, 0))),
        ((0, 1, 0), ((0, -3), (0, 0), (4, -2))),
        ((1, 0, 0), ((0, 0), (2, -2), (-14, 6))),
        ((1, 1, 0), ((0, 6), (0, -6), (3, 23))),
        ((2, 1, 0), ((-3, 1), (6, -2), (-23, 3))),
        ((2, 1, 1), ((2, 2), (9, 6), (-13, -10))),
    ),
    "exclude_nonnegative_2": (
        ((0, 0, 1), ((0, -6), (0, -1), (0, 0))),
        ((0, 1, 0), ((-4, 5), (0, 0), (3, 12))),
        ((1, 0, 0), ((0, 0), (5, -10), (-2, 0))),
        ((1, 1, 0), ((-11, 8), (11, -8), (-12, 6))),
        ((2, 1, 0), ((6, 8), (-12, -16), (6, -8))),
        ((2, 1, 1), ((-10, 0), (13, -6), (7, 6))),
    ),
    "exclude_nonnegative_3": (
        ((0, 0, 1), ((1, 4), (0, -1), (0, 0))),
        ((0, 1, 0), ((5, 3), (0, 0), (-14, 7))),
        ((1, 0, 0), ((0, 0), (19, -1), (11, -12))),
        ((1, 1, 0), ((3, 5), (-3, -5), (-11, -1))),
        ((2, 1, 0), ((11, 1), (-22, -2), (1, 1))),
        ((2, 1, 1), ((0, -6), (-7, -4), (7, 16))),
    ),
    "exclude_nonpositive_1": (
        ((0, 0, 1), ((1, 0), (-2, -2), (0, 0))),
        ((0, 1, 0), ((-1, -1), (0, 0), (-4, -4))),
        ((1, 0, 0), ((0, 0), (0, 4), (3, 8))),
        ((1, 1, 0), ((10, -4), (-10, 4), (-18, 12))),
        ((2, 1, 0), ((5, 7), (-10, -14), (-7, -13))),
        ((2, 1, 1), ((-4, 0), (17, -1), (-9, 1))),
    ),
    "exclude_nonpositive_2": (
        ((0, 0, 1), ((0, 1), (1, 0), (0, 0))),
        ((0, 1, 0), ((0, -1), (0, 0), (-1, -2))),
        ((1, 0, 0), ((0, 0), (5, 2), (13, -2))),
        ((1, 1, 0), ((-7, 2), (7, -2), (20, -12))),
        ((2, 1, 0), ((-6, 0), (12, 0), (17, 11))),
        ((2, 1, 1), ((0, 10), (-3, -4), (3, -16))),
    ),
    "exclude_nonpositive_3": (
        ((0, 0, 1), ((8, 7), (2, 6), (0, 0))),
        ((0, 1, 0), ((1, 1), (0, 0), (0, 4))),
        ((1, 0, 0), ((0, 0), (6, -2), (11, -4))),
        ((1, 1, 0), ((0, -12), (0, 12), (4, 16))),
        ((2, 1, 0), ((0, 6), (0, -12), (-4, -20))),
        ((2, 1, 1), ((8, 0), (-8, -10), (-8, 10))),
    ),
}

EXPECTED_REDUCED_RATES: dict[WitnessName, ReducedRates] = {
    "exclude_nonnegative_1": (
        Fraction(
            485_089_752_758_450_221_675_149_203_886_322_259_141_631_483_460_672_845,
            1_140_770_087_074_368_703_571_230_149_076_981_466_861_293_434_055_078,
        ),
        Fraction(-2_279_482_988_814, 10_648_540_903),
        Fraction(-833_988, 2_777_245),
    ),
    "exclude_nonnegative_2": (
        Fraction(
            -207_744_665_627_890_537_035_756_220_080_827_577_311_505_804_637_859_067,
            36_952_904_787_261_679_508_217_143_419_065_719_187_649_629_946_633,
        ),
        Fraction(29_889_693_741_678, 10_648_540_903),
        Fraction(3_199_197, 555_449),
    ),
    "exclude_nonnegative_3": (
        Fraction(
            -60_797_195_803_629_944_193_436_123_935_329_092_238_319_353_481_955_967_253,
            5_361_553_568_891_789_182_188_072_467_514_103_541_770_204_527_865_054,
        ),
        Fraction(60_255_400_385_520, 10_648_540_903),
        Fraction(12_049_458, 2_777_245),
    ),
    "exclude_nonpositive_1": (
        Fraction(
            -228_776_407_276_786_924_354_356_668_151_268_170_265_487_277_138_761_434,
            30_359_711_011_407_388_300_492_854_812_885_828_404_467_910_620_477,
        ),
        Fraction(240_186_506_822_069, 63_627_675_111),
        Fraction(10_642_833, 9_330_295),
    ),
    "exclude_nonpositive_2": (
        Fraction(
            221_529_001_672_732_953_912_838_302_669_885_812_229_524_267_644_052,
            482_729_184_549_089_349_851_689_640_492_666_134_377_618_446_175,
        ),
        Fraction(-14_134_624_831_279, 63_627_675_111),
        Fraction(-133_739, 287_086),
    ),
    "exclude_nonpositive_3": (
        Fraction(
            -958_041_046_971_293_449_524_009_056_014_876_564_819_684_294_923_484,
            230_119_783_652_743_500_413_141_408_482_327_797_261_755_696_415,
        ),
        Fraction(398_906_407_627_778, 190_883_025_333),
        Fraction(12_226_247, 1_866_059),
    ),
}

EXCLUDE_NONNEGATIVE_MULTIPLIERS = (
    Fraction(33_538_326_186_808_901_482),
    Fraction(1_265_874_795_627_238_386),
    Fraction(640_829_432_921_631_107),
)
EXCLUDE_NONPOSITIVE_MULTIPLIERS = (
    Fraction(5_940_121_349_321_696_440),
    Fraction(275_454_665_038_717_247_478),
    Fraction(18_551_053_361_294_880_027),
)

EXCLUDE_NONNEGATIVE_MARGIN = Fraction(
    -1_636_739_643_172_098_098_259_870_371_980_281_481_997_069_239_195_114_141_333_064_092_240_324_013_904_259_216_807_187_468_134_357_778_263_870_858_187_875_826_750_017_791_581_531_275_734_162_524_523,
    13_442_874_577_105_901_678_699_854_608_522_501_475_344_025_788_820_019_081_425_609_279_237_661_718_236_306_821_896_745_744_508_172_481_324_576_930_328_714_748_833_549_306,
)
EXCLUDE_NONPOSITIVE_MARGIN = Fraction(
    13_015_093_628_471_101_490_764_543_668_101_768_171_377_031_420_821_698_066_896_645_094_804_225_454_194_185_786_424_249_817_598_958_837_621_019_690_100_843_595_351_485_924_322_701_723_156,
    2_948_221_029_726_515_726_943_966_467_124_551_141_448_415_724_663_688_443_911_812_023_506_016_612_225_169_219_074_669_270_663_970_681_513_320_284_432_009_175,
)


def _gaussian(raw: RawComplex) -> exact.Gaussian:
    return Fraction(raw[0]), Fraction(raw[1])


def _build(name: WitnessName) -> exact.ExactField:
    field: exact.ExactField = {}
    for mode, raw_vector in WITNESSES[name]:
        first, second, third = raw_vector
        exact._set_hermitian_mode(
            field,
            mode,
            (_gaussian(first), _gaussian(second), _gaussian(third)),
        )
    return field


@cache
def _packet(name: WitnessName) -> weighted.WeightedPacket:
    return weighted._weighted_packet(_build(name))


def _reduced_rates(packet: weighted.WeightedPacket) -> ReducedRates:
    residual_energy = packet.residual_norm_squared
    return (
        packet.c_zero / residual_energy,
        packet.c_stretching / residual_energy,
        packet.c_dissipation / residual_energy,
    )


def _weighted_rate_sum(
    names: tuple[WitnessName, ...],
    multipliers: tuple[Fraction, Fraction, Fraction],
    coordinate: int,
) -> Fraction:
    return sum(
        (
            multiplier * _reduced_rates(_packet(name))[coordinate]
            for name, multiplier in zip(names, multipliers, strict=True)
        ),
        start=Fraction(),
    )


def _canonical(field: exact.ExactField) -> tuple[tuple[exact.Mode, exact.ExactVector], ...]:
    return tuple(sorted(field.items()))


def _velocity_bar(shape: exact.ExactField) -> exact.ExactField:
    norm = moving._inner(shape, shape)
    nonlinear = exact._nonlinear(shape)
    stretching = moving._inner(shape, nonlinear)
    lambda_shape = moving._lambda(shape)
    dissipation = moving._inner(shape, lambda_shape)
    z_bar = moving._add(
        moving._scale(nonlinear, norm / stretching),
        moving._scale(lambda_shape, -norm / dissipation),
    )
    return moving._scale(z_bar, Fraction(3, 2))


def test_exact_common_fibers_and_reduced_rates() -> None:
    packets = {name: _packet(name) for name in WITNESSES}
    assert {
        name: (packet.norm, packet.stretching, packet.dissipation)
        for name, packet in packets.items()
    } == {
        **{
            name: (Fraction(13_600), Fraction(6_052), Fraction(63_200))
            for name in EXCLUDE_NONNEGATIVE
        },
        **{
            name: (Fraction(13_600), Fraction(7_176), Fraction(63_200))
            for name in EXCLUDE_NONPOSITIVE
        },
    }
    assert {
        name: _reduced_rates(packet) for name, packet in packets.items()
    } == EXPECTED_REDUCED_RATES
    assert {packet.dissipation / packet.norm for packet in packets.values()} == {Fraction(79, 17)}
    assert {packet.stretching**2 / packet.norm**3 for packet in packets.values()} == {
        Fraction(7_921, 544_000_000),
        Fraction(804_609, 39_304_000_000),
    }


def test_positive_farkas_multipliers_exclude_both_universal_signs() -> None:
    assert all(multiplier > 0 for multiplier in EXCLUDE_NONNEGATIVE_MULTIPLIERS)
    assert _weighted_rate_sum(EXCLUDE_NONNEGATIVE, EXCLUDE_NONNEGATIVE_MULTIPLIERS, 1) == 0
    assert _weighted_rate_sum(EXCLUDE_NONNEGATIVE, EXCLUDE_NONNEGATIVE_MULTIPLIERS, 2) == 0
    assert (
        _weighted_rate_sum(EXCLUDE_NONNEGATIVE, EXCLUDE_NONNEGATIVE_MULTIPLIERS, 0)
        == EXCLUDE_NONNEGATIVE_MARGIN
        < 0
    )

    assert all(multiplier > 0 for multiplier in EXCLUDE_NONPOSITIVE_MULTIPLIERS)
    assert _weighted_rate_sum(EXCLUDE_NONPOSITIVE, EXCLUDE_NONPOSITIVE_MULTIPLIERS, 1) == 0
    assert _weighted_rate_sum(EXCLUDE_NONPOSITIVE, EXCLUDE_NONPOSITIVE_MULTIPLIERS, 2) == 0
    assert (
        _weighted_rate_sum(EXCLUDE_NONPOSITIVE, EXCLUDE_NONPOSITIVE_MULTIPLIERS, 0)
        == EXCLUDE_NONPOSITIVE_MARGIN
        > 0
    )


def test_all_fields_and_dynamics_are_distinct_and_admissible() -> None:
    shapes = {name: _build(name) for name in WITNESSES}
    velocities = {name: _velocity_bar(shape) for name, shape in shapes.items()}
    assert len({_canonical(shape) for shape in shapes.values()}) == len(WITNESSES)
    assert len({_canonical(velocity) for velocity in velocities.values()}) == len(WITNESSES)

    for name, shape in shapes.items():
        packet = _packet(name)
        representatives = tuple(mode for mode in shape if moving._is_representative(mode))
        assert len(representatives) == 6
        assert integer_lattice_rank(representatives) == 3
        assert packet.norm > 0
        assert packet.stretching > 0
        assert packet.dissipation > 0
        assert packet.residual_norm_squared > 0
        assert packet.gram_determinant_bar > 0
        assert (
            packet.base_representatives,
            packet.base_directions,
            packet.directional_representatives,
            packet.directional_directions,
            packet.derivative_support,
            packet.old_derivative_support,
            packet.restored_derivative_support,
            packet.outside_directional_support,
        ) == (29, 116, 77, 308, 154, 58, 96, 0)
        assert packet.restored_pairing == 0
        assert packet.direct_field_identity
        assert packet.direct_scalar_identity
        assert all(
            exact._vector_dot(exact._mode_vector(mode), coefficient) == exact.ZERO_GAUSSIAN
            for mode, coefficient in shape.items()
        )
        assert all(
            shape[exact._negate_mode(mode)] == exact._vector_conjugate(coefficient)
            for mode, coefficient in shape.items()
        )


def test_proof_states_the_exact_theorem_search_provenance_and_boundaries() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "Phi:U->(0,infinity)",
        "not that its domain may omit one of the two certified points",
        "r_0+a r_S+b r_D",
        "Q_w=13600",
        "S(w)=6052",
        "S(w)=7176",
        "D(w)=63200",
        "33538326186808901482",
        "5940121349321696440",
        "162292",
        "24568",
        "K union M union (K+M)",
        "no one-trajectory persistence",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
