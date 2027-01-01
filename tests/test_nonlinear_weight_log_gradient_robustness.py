from __future__ import annotations

from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Literal

import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_weighted_normal_residual_monomial_obstruction as weighted

from ns_persistence.lattice import integer_lattice_rank

type ExactField = exact.ExactField
type ExactTriple = tuple[Fraction, Fraction, Fraction]
type B21Name = Literal["a", "b", "c", "d", "e"]
type PhaseName = Literal["1", "-1", "i", "-i"]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "nonlinear-weight-log-gradient-robustness.md"
)
ZERO = Fraction(0)

B21_EXPECTED: tuple[tuple[B21Name, ExactTriple], ...] = (
    (
        "a",
        (
            Fraction(
                -3_229_973_415_810_786_270_736_950_059_825_784_755,
                3_536_201_359_533_131_529_115_701_691_008,
            ),
            Fraction(
                32_637_417_138_703_264_624_590_336_625,
                71_382_064_176_918_840_451_392,
            ),
            Fraction(
                -7_313_417_770_054_828_607_961_875,
                6_629_222_246_883_053_123_592,
            ),
        ),
    ),
    (
        "b",
        (
            Fraction(
                1_996_859_672_112_242_435_502_302_399_809_138_673_684_087,
                305_623_242_854_021_888_702_360_818_021_350,
            ),
            Fraction(
                -20_291_165_920_524_915_804_590_004_214_944_767,
                6_230_223_590_934_918_778_347_375,
            ),
            Fraction(
                -5_504_705_236_312_668_199_409_389,
                36_281_621_766_960_217_725,
            ),
        ),
    ),
    (
        "c",
        (
            Fraction(
                -53_145_032_607_174_940_840_933_651,
                21_394_732_347_016_758_000,
            ),
            Fraction(679_638_044_568_920_861_701, 558_399_877_812_000),
            Fraction(17_943_035_741_302_732, 15_381_848_486_025),
        ),
    ),
    (
        "d",
        (
            Fraction(
                12_494_910_508_859_879_437_747_025_123_079_460_551_403_654_207_151,
                238_315_540_474_145_017_338_029_941_604_967_900_000,
            ),
            Fraction(
                -3_393_117_437_138_960_579_789_547_128_354_837_233,
                130_151_167_614_895_120_516_012_500,
            ),
            Fraction(
                -3_762_232_213_348_730_443_865_832_293_596_163,
                1_528_231_796_525_021_594_108_388_750,
            ),
        ),
    ),
    (
        "e",
        (
            Fraction(
                -3_484_391_470_306_841_391_559_301_577_653_677,
                568_398_640_987_815_037_997_722_031_250,
            ),
            Fraction(
                81_386_760_158_477_548_294_606_073,
                18_447_250_004_286_141_093_750,
            ),
            Fraction(649_843_949_529_414_644_293, 11_799_073_537_254_125_625),
        ),
    ),
)

ABC_MULTIPLIERS = (
    Fraction(1),
    Fraction(
        79_426_011_450_186_331_480_755_606_692_755_445_609_451_305_535_484_375,
        153_024_530_097_289_331_131_459_116_215_547_923_495_047_287_207_145_135_512,
    ),
    Fraction(
        157_272_763_300_606_970_222_349_640_120_575_585_906_700_765_859_375,
        155_216_751_776_500_856_073_047_358_513_407_260_738_972_626_180_498,
    ),
)
DAE_MULTIPLIERS = (
    Fraction(1),
    Fraction(
        1_853_471_864_362_932_152_066_507_580_606_873_332_833_531_846_608_132_139_252_438_368_736,
        39_084_328_742_996_264_811_312_105_804_954_043_169_643_525_468_676_168_651_171_875,
    ),
    Fraction(
        33_557_888_236_732_527_629_738_217_586_937_532_915_346_138_129_721_687_135_871_275_125,
        33_739_973_088_503_795_222_689_297_579_334_643_979_653_002_729_235_926_863_626,
    ),
)

KAPPA_ABC = Fraction(
    -128_573_431_114_423_827_476_839_787_125_588_481_054_075_945_358_751_600_982_529_349_584_402_112_783_198_189_059_475_161_037_547_015,
    3_292_039_950_489_150_747_875_389_993_843_573_096_814_258_747_583_984_297_027_177_367_035_989_730_294_291_526_751_020_151_424,
)
M_ABC = Fraction(
    68_103_854_648_006_043_668_542_381_602_570_355_919_038_132_625,
    20_129_504_263_119_597_102_629_666_097_545_393_204_052,
)
DELTA_ABC = Fraction(
    180_002_803_560_193_358_467_575_701_975_823_873_475_706_323_502_252_241_375_541_089_418_162_957_896_477_464_683_265_225_452_565_821,
    15_593_074_240_384_441_530_413_751_990_051_088_436_511_323_631_555_978_324_755_908_516_577_127_824_934_971_952_837_036_074_832_885_600,
)
KAPPA_DAE = Fraction(
    139_822_027_822_027_551_975_958_908_724_590_082_397_521_756_570_271_865_380_748_378_244_748_411_555_830_924_009_460_582_669_903_165_352_585_405_069_769,
    46_339_978_050_358_605_298_327_450_443_971_103_776_729_400_342_443_502_038_291_818_788_077_226_736_348_169_370_013_650_308_179_882_500_000,
)
M_DAE = Fraction(
    9_210_622_914_489_239_879_068_205_959_365_783_469_221_539_274_121_919_556_239,
    176_277_392_290_051_677_138_842_749_864_097_263_785_352_331_250,
)
DELTA_DAE = Fraction(
    2_168_018_665_933_164_094_955_404_597_779_450_210_061_894_415_987_345_376_719_153_679_387_660_855_532_087_575_542_471_007_239_594_457_578_115_533,
    37_543_575_407_715_989_870_017_650_119_939_035_966_275_979_669_527_532_341_512_993_773_159_056_208_515_677_054_160_894_254_294_321_894_703_161_200,
)

PHASES: tuple[tuple[PhaseName, exact.Gaussian], ...] = (
    ("1", (Fraction(1), ZERO)),
    ("-1", (Fraction(-1), ZERO)),
    ("i", (ZERO, Fraction(1))),
    ("-i", (ZERO, Fraction(-1))),
)

PHASE_EXPECTED: tuple[
    tuple[PhaseName, ExactTriple, Fraction, tuple[Fraction, Fraction, Fraction]], ...
] = (
    (
        "1",
        (
            Fraction(
                6_591_303_944_635_969_996_254_677_302_189_477_895_271_698_775_413,
                4_474_956_459_582_904_639_136_894_684_198_145_708_750,
            ),
            Fraction(
                -789_017_379_635_710_434_129_723_716_624_440_541_083,
                1_075_443_946_407_866_100_023_755_582_500,
            ),
            Fraction(
                -515_337_379_477_394_397_445_066_464_288_388,
                37_897_545_080_168_811_675_273_796_875,
            ),
        ),
        Fraction(9_012_794_877_717, 33_837_602_500),
        (
            Fraction(1_169_036),
            Fraction(6_777_460),
            Fraction(-469_849_708, 2145),
        ),
    ),
    (
        "-1",
        (
            Fraction(
                1_236_954_679_486_933_383_897_118_821_619_359_047_949_371_187_527,
                2_439_032_139_971_697_416_526_076_913_898_164_876_250,
            ),
            Fraction(
                -346_370_866_982_420_815_415_775_914_058_638_348_983,
                1_375_190_176_052_809_272_967_098_502_500,
            ),
            Fraction(
                -862_565_104_878_608_336_147_248_444_603_588,
                48_460_295_736_325_910_018_539_546_875,
            ),
        ),
        Fraction(11_524_828_435_749, 33_837_602_500),
        (
            Fraction(1_494_860),
            Fraction(8_820_724),
            Fraction(-123_183_388, 2145),
        ),
    ),
    (
        "i",
        (
            Fraction(
                2_640_845_367_746_165_102_260_370_619_258_889_786_310_744_947_763,
                2_342_576_374_343_178_764_442_711_282_734_236_976_250,
            ),
            Fraction(
                -756_481_023_558_599_648_156_915_218_466_367_983_683,
                1_347_723_741_928_007_467_785_784_522_500,
            ),
            Fraction(
                -763_976_969_679_308_727_025_640_220_781_588,
                47_492_406_680_914_932_533_343_421_875,
            ),
        ),
        Fraction(11_294_645_042_541, 33_837_602_500),
        (
            Fraction(1_465_004),
            Fraction(8_716_468),
            Fraction(-303_843_868, 2145),
        ),
    ),
    (
        "-i",
        (
            Fraction(
                140_111_689_178_229_311_624_666_312_145_916_793_641_622_110_123,
                134_470_078_908_337_588_377_913_146_977_187_656_250,
            ),
            Fraction(
                -572_136_709_589_867_286_230_870_048_544_937_568_383,
                1_102_910_380_532_667_905_205_069_562_500,
            ),
            Fraction(
                -607_079_982_924_736_100_882_061_905_262_388,
                38_865_434_135_579_789_160_469_921_875,
            ),
        ),
        Fraction(369_719_130_837, 1_353_504_100),
        (
            Fraction(1_198_892),
            Fraction(6_881_716),
            Fraction(-289_189_228, 2145),
        ),
    ),
)

PHASE_NEGATIVE_AT_THREE: tuple[tuple[PhaseName, Fraction], ...] = (
    (
        "1",
        Fraction(
            -260_646_022_114_487_562_424_681_134_150_511_502_060_667_898_493,
            357_996_516_766_632_371_130_951_574_735_851_656_700,
        ),
    ),
    (
        "-1",
        Fraction(
            -22_036_783_032_743_055_963_876_343_910_853_621_480_942_060_989,
            88_692_077_817_152_633_328_220_978_687_205_995_500,
        ),
    ),
    (
        "i",
        Fraction(
            -173_845_095_473_948_004_602_504_558_855_256_746_487_778_662_481,
            312_343_516_579_090_501_925_694_837_697_898_263_500,
        ),
    ),
    (
        "-i",
        Fraction(
            -138_316_168_516_328_903_081_211_839_630_466_203_613_057_741_619,
            268_940_157_816_675_176_755_826_293_954_375_312_500,
        ),
    ),
)


def _complex(real: int, imaginary: int = 0) -> exact.Gaussian:
    return Fraction(real), Fraction(imaginary)


def _vector(
    first: exact.Gaussian,
    second: exact.Gaussian,
    third: exact.Gaussian,
) -> exact.ExactVector:
    return first, second, third


def _phase_scalar(name: PhaseName) -> exact.Gaussian:
    return dict(PHASES)[name]


def _phase_shape(name: PhaseName) -> ExactField:
    shape: ExactField = {}
    moving._set_mode(
        shape,
        (1, 0, 0),
        _vector(_complex(0), _complex(3, -3), _complex(-1, -3)),
    )
    moving._set_mode(
        shape,
        (0, 1, 0),
        _vector(_complex(-2, -1), _complex(0), _complex(-2, 1)),
    )
    moving._set_mode(
        shape,
        (1, 1, 0),
        _vector(_complex(1, 2), _complex(-1, -2), _complex(-1)),
    )
    moving._set_mode(
        shape,
        (0, 0, 1),
        _vector(_complex(-3, 3), _complex(0), _complex(0)),
    )
    moving._set_mode(
        shape,
        (1, 2, 0),
        _vector(_complex(12, -12), _complex(-6, 6), _complex(6, -4)),
    )
    moving._set_mode(
        shape,
        (0, 2, 1),
        exact._vector_scale(
            _vector(_complex(10, 5), _complex(-2, -1), _complex(4, 2)),
            _phase_scalar(name),
        ),
    )
    return shape


@cache
def _phase_packet(name: PhaseName) -> weighted.WeightedPacket:
    return weighted._weighted_packet(_phase_shape(name))


def _triple(packet: weighted.WeightedPacket) -> ExactTriple:
    return packet.c_zero, packet.c_stretching, packet.c_dissipation


def _weighted_sum(
    names: tuple[B21Name, B21Name, B21Name],
    multipliers: tuple[Fraction, Fraction, Fraction],
    coordinate: int,
) -> Fraction:
    packets = {name: weighted._packet(name) for name in names}
    return sum(
        (
            multiplier
            * (
                packets[name].c_zero,
                packets[name].c_stretching,
                packets[name].c_dissipation,
            )[coordinate]
            for name, multiplier in zip(names, multipliers, strict=True)
        ),
        start=Fraction(0),
    )


def _absolute_coefficient_sum(
    names: tuple[B21Name, B21Name, B21Name],
    multipliers: tuple[Fraction, Fraction, Fraction],
) -> Fraction:
    packets = {name: weighted._packet(name) for name in names}
    return sum(
        (
            multiplier * (abs(packets[name].c_stretching) + abs(packets[name].c_dissipation))
            for name, multiplier in zip(names, multipliers, strict=True)
        ),
        start=Fraction(0),
    )


def test_general_positive_weight_law_and_exact_b21_triples() -> None:
    for name, expected in B21_EXPECTED:
        assert _triple(weighted._packet(name)) == expected

    packet = weighted._packet("a")
    normalized_dissipation = packet.dissipation / packet.norm
    logarithmic_dissipation_derivative = normalized_dissipation / (1 + normalized_dissipation)
    bracket = packet.c_zero + logarithmic_dissipation_derivative * packet.c_dissipation
    direct_product_rule = (
        (1 + normalized_dissipation) * packet.c_zero + normalized_dissipation * packet.c_dissipation
    ) / (1 + normalized_dissipation)
    assert bracket == direct_product_rule


def test_positive_farkas_multipliers_give_exact_robustness_radii() -> None:
    abc: tuple[B21Name, B21Name, B21Name] = ("a", "b", "c")
    dae: tuple[B21Name, B21Name, B21Name] = ("d", "a", "e")
    assert all(multiplier > 0 for multiplier in ABC_MULTIPLIERS)
    assert all(multiplier > 0 for multiplier in DAE_MULTIPLIERS)

    assert _weighted_sum(abc, ABC_MULTIPLIERS, 1) == 0
    assert _weighted_sum(abc, ABC_MULTIPLIERS, 2) == 0
    assert _weighted_sum(abc, ABC_MULTIPLIERS, 0) == KAPPA_ABC < 0
    assert _absolute_coefficient_sum(abc, ABC_MULTIPLIERS) == M_ABC > 0
    assert -KAPPA_ABC / M_ABC == DELTA_ABC > 0

    assert _weighted_sum(dae, DAE_MULTIPLIERS, 1) == 0
    assert _weighted_sum(dae, DAE_MULTIPLIERS, 2) == 0
    assert _weighted_sum(dae, DAE_MULTIPLIERS, 0) == KAPPA_DAE > 0
    assert _absolute_coefficient_sum(dae, DAE_MULTIPLIERS) == M_DAE > 0
    assert KAPPA_DAE / M_DAE == DELTA_DAE > 0
    assert DELTA_ABC < DELTA_DAE

    strict_oscillation = DELTA_ABC / 2
    assert KAPPA_ABC + strict_oscillation * M_ABC < 0
    assert KAPPA_DAE - strict_oscillation * M_DAE > 0


def test_four_phase_twists_share_invariants_but_retain_both_feasible_orientations() -> None:
    expected_by_name = {
        name: (triple, gram, dynamics) for name, triple, gram, dynamics in PHASE_EXPECTED
    }
    negative_by_name = dict(PHASE_NEGATIVE_AT_THREE)
    dynamics_seen: set[tuple[Fraction, Fraction, Fraction]] = set()
    grams_seen: set[Fraction] = set()

    for name, _ in PHASES:
        shape = _phase_shape(name)
        nonlinear = exact._nonlinear(shape)
        packet = _phase_packet(name)
        triple, normalized_gram, expected_dynamics = expected_by_name[name]
        positive_support = tuple(mode for mode in shape if moving._is_representative(mode))
        dynamics = (
            moving._inner(nonlinear, nonlinear),
            moving._inner(nonlinear, moving._lambda(nonlinear)),
            moving._stretching_derivative(shape, nonlinear),
        )

        assert integer_lattice_rank(positive_support) == 3
        assert (
            packet.norm,
            packet.stretching,
            packet.dissipation,
        ) == (Fraction(5776), Fraction(312), Fraction(28_300))
        assert (
            packet.stretching**2 / packet.norm**3,
            packet.dissipation / packet.norm,
        ) == (Fraction(1521, 3_010_936_384), Fraction(7075, 1444))
        assert Fraction(39, 54_872) ** 2 == packet.stretching**2 / packet.norm**3
        assert dynamics == expected_dynamics
        assert packet.gram_determinant_bar / packet.norm**2 == normalized_gram > 0
        assert _triple(packet) == triple
        assert packet.c_zero > 0
        assert packet.c_zero + 3 * packet.c_stretching == negative_by_name[name] < 0
        assert packet.outside_directional_support == 0
        assert packet.restored_pairing == 0
        assert packet.restored_derivative_support > 0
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
        dynamics_seen.add(dynamics)
        grams_seen.add(normalized_gram)

    assert len(dynamics_seen) == len(PHASES)
    assert len(grams_seen) == len(PHASES)


def test_exact_invariant_points_are_distinct_and_dilation_preserves_coefficients() -> None:
    invariant_points = (
        (Fraction(19_602, 244_140_625), Fraction(2347, 625)),
        (Fraction(361, 1_064_964_240), Fraction(1127, 237)),
        (Fraction(9, 109_744), Fraction(119, 76)),
        (Fraction(4050, 201_539_270_647), Fraction(28_533, 5863)),
        (Fraction(24_025, 36_382_894), Fraction(461, 263)),
    )
    assert len(set(invariant_points)) == 5

    shape = _phase_shape("1")
    packet = _phase_packet("1")
    dilation = 3
    dilated = weighted._weighted_packet(moving._dilate(shape, dilation))
    assert dilated.norm == packet.norm
    assert dilated.stretching == packet.stretching
    assert dilated.dissipation == dilation**2 * packet.dissipation
    assert dilated.residual_norm_squared == packet.residual_norm_squared
    assert _triple(dilated) == _triple(packet)


def test_proof_records_the_exact_theorem_and_strict_limitations() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "(d_tau(Phi e))/Phi=C_0+aC_p+bC_q",
        "a=S partial_S log Phi=partial_(log S) log Phi",
        "lambda_A c_A+lambda_B c_B+lambda_C c_C=0",
        "mu_D c_D+mu_A c_A+mu_E c_E=0",
        "180002803560193358467575701975823873475706323502252241375541089418162957896477464683265225452565821",
        "delta_ABC<delta_DAE",
        "arbitrary first jets can be assigned",
        "(S,D)=(39/54872,7075/1444)",
        "common jet `g=(3,0)` makes them all strictly negative",
        "does not exclude every positive `C^1` weight",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
