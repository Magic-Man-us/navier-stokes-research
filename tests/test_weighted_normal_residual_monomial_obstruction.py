from __future__ import annotations

from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Literal

import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
from pydantic import BaseModel, ConfigDict

from ns_persistence.lattice import integer_lattice_rank

type ExactField = exact.ExactField
type WitnessName = Literal["positive_f", "negative_f", "a", "b", "c", "d", "e"]
type RawComplex = tuple[int, int]
type RawVector = tuple[RawComplex, RawComplex, RawComplex]
type RawMode = tuple[exact.Mode, RawVector]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "weighted-normal-residual-monomial-obstruction.md"
)


class WeightedPacket(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    norm: Fraction
    stretching: Fraction
    dissipation: Fraction
    base_representatives: int
    base_directions: int
    directional_representatives: int
    directional_directions: int
    derivative_support: int
    old_derivative_support: int
    restored_derivative_support: int
    outside_directional_support: int
    restored_pairing: Fraction
    gram_determinant_bar: Fraction
    alpha: tuple[Fraction, Fraction]
    residual_norm_squared: Fraction
    rate: Fraction
    f_rate: Fraction
    c_zero: Fraction
    c_stretching: Fraction
    c_dissipation: Fraction
    direct_field_identity: bool
    direct_scalar_identity: bool


WITNESSES: dict[WitnessName, tuple[RawMode, ...]] = {
    "positive_f": (
        ((1, 0, 0), ((0, 0), (-1, 1), (-1, 3))),
        ((0, 1, 0), ((-1, -3), (0, 0), (3, 1))),
        ((1, 1, 0), ((0, 0), (0, 0), (-1, -1))),
        ((0, 0, 1), ((-3, 3), (3, 3), (0, 0))),
    ),
    "negative_f": (
        ((1, 0, 0), ((0, 0), (2, -2), (-1, -3))),
        ((0, 1, 0), ((2, 4), (0, 0), (4, 2))),
        ((1, 1, 0), ((-5, -2), (5, 2), (3, -2))),
        ((0, 0, 1), ((4, 3), (1, 1), (0, 0))),
        ((0, 2, 1), ((10, 0), (-4, -3), (8, 6))),
    ),
    "a": (
        ((1, 0, 0), ((0, 0), (4, -3), (0, 3))),
        ((0, 1, 0), ((4, -4), (0, 0), (3, 4))),
        ((1, 1, 0), ((4, 2), (-4, -2), (0, -1))),
        ((0, 0, 1), ((-1, -3), (-4, 4), (0, 0))),
        ((2, 1, 0), ((3, 2), (-6, -4), (1, 4))),
    ),
    "b": (
        ((1, 0, 0), ((0, 0), (-1, -4), (1, -4))),
        ((0, 1, 0), ((0, 4), (0, 0), (-3, 2))),
        ((1, 1, 0), ((-4, -2), (4, 2), (1, -3))),
        ((0, 0, 1), ((-2, -1), (1, -1), (0, 0))),
        ((0, 1, 2), ((-10, 5), (6, -2), (-3, 1))),
        ((0, 2, 1), ((-10, -10), (2, 3), (-4, -6))),
    ),
    "c": (
        ((1, 0, 0), ((0, 0), (2, 2), (1, -3))),
        ((0, 1, 0), ((-1, -3), (0, 0), (4, -1))),
        ((1, 1, 0), ((0, -2), (0, 2), (4, 3))),
        ((0, 0, 1), ((1, -2), (0, 4), (0, 0))),
        ((1, 0, 1), ((2, -1), (0, 0), (-2, 1))),
    ),
    "d": (
        ((1, 0, 0), ((0, 0), (2, -2), (-2, 1))),
        ((0, 1, 0), ((-4, -4), (0, 0), (1, 2))),
        ((1, 1, 0), ((4, 3), (-4, -3), (3, -4))),
        ((0, 0, 1), ((-4, 0), (-4, -1), (0, 0))),
        ((0, 1, 2), ((-20, 0), (-6, 2), (3, -1))),
        ((1, 0, 2), ((16, 16), (6, 0), (-8, -8))),
    ),
    "e": (
        ((1, 0, 0), ((0, 0), (3, -4), (0, -3))),
        ((0, 1, 0), ((-3, -2), (0, 0), (-2, 0))),
        ((1, 1, 0), ((-3, -3), (3, 3), (3, 2))),
        ((0, 0, 1), ((0, -2), (-3, -1), (0, 0))),
        ((0, 1, 1), ((4, -4), (0, -3), (0, 3))),
    ),
}


def _gaussian(raw: RawComplex) -> exact.Gaussian:
    return Fraction(raw[0]), Fraction(raw[1])


def _build(name: WitnessName) -> ExactField:
    field: ExactField = {}
    for mode, raw_vector in WITNESSES[name]:
        first, second, third = raw_vector
        exact._set_hermitian_mode(
            field,
            mode,
            (_gaussian(first), _gaussian(second), _gaussian(third)),
        )
    return field


def _bar_tangent_projection(
    shape: ExactField,
    norm: Fraction,
    field: ExactField,
) -> ExactField:
    return moving._add(
        field,
        moving._scale(shape, -moving._inner(shape, field) / norm),
    )


def _signed_modes(modes: tuple[exact.Mode, ...]) -> set[exact.Mode]:
    return {signed_mode for mode in modes for signed_mode in (mode, exact._negate_mode(mode))}


def _weighted_packet(shape: ExactField) -> WeightedPacket:
    norm = moving._inner(shape, shape)
    nonlinear = exact._nonlinear(shape)
    lambda_shape = moving._lambda(shape)
    stretching = moving._inner(shape, nonlinear)
    dissipation = moving._inner(shape, lambda_shape)
    stretching_gradient = moving._stretching_gradient(shape)

    tangent_gradient_bar = moving._add(
        moving._scale(stretching_gradient, norm / stretching),
        moving._scale(lambda_shape, -2 * norm / dissipation),
        moving._scale(shape, Fraction(-1)),
    )
    y_bar = moving._add(
        moving._scale(nonlinear, norm / (2 * stretching)),
        moving._scale(shape, Fraction(-1, 2)),
    )
    z_bar = moving._add(
        moving._scale(nonlinear, norm / stretching),
        moving._scale(lambda_shape, -norm / dissipation),
    )
    frame = y_bar, z_bar
    gram = moving._gram(frame)
    alpha = moving._solve(
        gram,
        tuple(moving._inner(tangent_gradient_bar, field) for field in frame),
    )
    residual_bar = moving._add(
        tangent_gradient_bar,
        moving._scale(y_bar, -alpha[0]),
        moving._scale(z_bar, -alpha[1]),
    )
    residual_norm_squared = moving._inner(residual_bar, residual_bar) / norm

    velocity_bar = moving._scale(z_bar, Fraction(3, 2))
    stretching_rate_bar = moving._stretching_derivative(shape, velocity_bar)
    dissipation_rate_bar = 2 * moving._inner(velocity_bar, lambda_shape)
    gradient_rate_bar = moving._stretching_gradient_derivative(shape, velocity_bar)
    tangent_gradient_rate_bar = _bar_tangent_projection(
        shape,
        norm,
        moving._add(
            moving._scale(gradient_rate_bar, norm / stretching),
            moving._scale(
                stretching_gradient,
                -norm * stretching_rate_bar / stretching**2,
            ),
            moving._scale(moving._lambda(velocity_bar), -2 * norm / dissipation),
            moving._scale(
                lambda_shape,
                2 * norm * dissipation_rate_bar / dissipation**2,
            ),
            moving._scale(velocity_bar, Fraction(-1)),
        ),
    )

    nonlinear_rate_bar = exact._linearized_nonlinear(shape, velocity_bar)
    y_rate_bar = _bar_tangent_projection(
        shape,
        norm,
        moving._add(
            moving._scale(nonlinear_rate_bar, norm / (2 * stretching)),
            moving._scale(
                nonlinear,
                -norm * stretching_rate_bar / (2 * stretching**2),
            ),
            moving._scale(velocity_bar, Fraction(-1, 2)),
        ),
    )
    z_rate_bar = _bar_tangent_projection(
        shape,
        norm,
        moving._add(
            moving._scale(nonlinear_rate_bar, norm / stretching),
            moving._scale(
                nonlinear,
                -norm * stretching_rate_bar / stretching**2,
            ),
            moving._scale(moving._lambda(velocity_bar), -norm / dissipation),
            moving._scale(
                lambda_shape,
                norm * dissipation_rate_bar / dissipation**2,
            ),
        ),
    )
    frame_rate = y_rate_bar, z_rate_bar
    shortened_rate_field_bar = moving._add(
        tangent_gradient_rate_bar,
        moving._scale(y_rate_bar, -alpha[0]),
        moving._scale(z_rate_bar, -alpha[1]),
    )
    rate = moving._inner(residual_bar, shortened_rate_field_bar) / norm

    gram_rate = tuple(
        tuple(
            moving._inner(frame_rate[row], frame[column])
            + moving._inner(frame[row], frame_rate[column])
            for column in range(2)
        )
        for row in range(2)
    )
    action_rate = tuple(
        moving._inner(frame_rate[index], tangent_gradient_bar)
        + moving._inner(frame[index], tangent_gradient_rate_bar)
        for index in range(2)
    )
    alpha_rate = moving._solve(
        gram,
        tuple(
            action_rate[row] - sum(gram_rate[row][column] * alpha[column] for column in range(2))
            for row in range(2)
        ),
    )
    direct_rate_field_bar = _bar_tangent_projection(
        shape,
        norm,
        moving._add(
            shortened_rate_field_bar,
            moving._scale(y_bar, -alpha_rate[0]),
            moving._scale(z_bar, -alpha_rate[1]),
        ),
    )

    base_modes = moving._complete_modes(shape)
    directional_modes = moving._directional_complete_modes(shape, velocity_bar)
    base_signed = _signed_modes(base_modes)
    directional_signed = _signed_modes(directional_modes)
    derivative_support = set(tangent_gradient_rate_bar)
    restored_derivative = {
        mode: coefficient
        for mode, coefficient in tangent_gradient_rate_bar.items()
        if mode not in base_signed
    }

    c_zero = 2 * rate
    c_stretching = residual_norm_squared * stretching_rate_bar / stretching
    c_dissipation = residual_norm_squared * dissipation_rate_bar / dissipation
    f_rate = stretching**2 * (c_zero + 2 * c_stretching) / (2 * norm**3)
    direct_rate = moving._inner(residual_bar, direct_rate_field_bar) / norm
    return WeightedPacket(
        norm=norm,
        stretching=stretching,
        dissipation=dissipation,
        base_representatives=len(base_modes),
        base_directions=4 * len(base_modes),
        directional_representatives=len(directional_modes),
        directional_directions=4 * len(directional_modes),
        derivative_support=len(derivative_support),
        old_derivative_support=len(derivative_support & base_signed),
        restored_derivative_support=len(restored_derivative),
        outside_directional_support=len(derivative_support - directional_signed),
        restored_pairing=moving._inner(residual_bar, restored_derivative) / norm,
        gram_determinant_bar=moving._determinant_2(gram),
        alpha=(alpha[0], alpha[1]),
        residual_norm_squared=residual_norm_squared,
        rate=rate,
        f_rate=f_rate,
        c_zero=c_zero,
        c_stretching=c_stretching,
        c_dissipation=c_dissipation,
        direct_field_identity=direct_rate_field_bar
        == _bar_tangent_projection(
            shape,
            norm,
            moving._add(
                tangent_gradient_rate_bar,
                moving._scale(y_rate_bar, -alpha[0]),
                moving._scale(z_rate_bar, -alpha[1]),
                moving._scale(y_bar, -alpha_rate[0]),
                moving._scale(z_bar, -alpha_rate[1]),
            ),
        ),
        direct_scalar_identity=direct_rate == rate,
    )


@cache
def _packet(name: WitnessName) -> WeightedPacket:
    return _weighted_packet(_build(name))


def _line(packet: WeightedPacket) -> tuple[Fraction, Fraction, bool]:
    return (
        -packet.c_zero / packet.c_stretching,
        -packet.c_dissipation / packet.c_stretching,
        packet.c_stretching > 0,
    )


def test_natural_desingularized_energy_has_both_exact_threshold_signs() -> None:
    positive = _packet("positive_f")
    negative = _packet("negative_f")
    assert (
        positive.norm,
        positive.stretching,
        positive.dissipation,
        positive.base_representatives,
        positive.directional_representatives,
        positive.derivative_support,
        positive.old_derivative_support,
        positive.restored_derivative_support,
    ) == (Fraction(144), Fraction(8), Fraction(152), 17, 41, 80, 32, 48)
    assert (
        negative.norm,
        negative.stretching,
        negative.dissipation,
        negative.base_representatives,
        negative.directional_representatives,
        negative.derivative_support,
        negative.old_derivative_support,
        negative.restored_derivative_support,
    ) == (Fraction(2704), Fraction(4), Fraction(11_988), 25, 66, 128, 46, 82)
    assert positive.f_rate == Fraction(124_021_795_513, 87_723_866_400) > 0
    assert (
        negative.f_rate
        == Fraction(
            -800_498_865_674_245_757_518_778_733_880_153_631,
            21_333_078_106_102_388_793_317_265_340_453_800,
        )
        < 0
    )
    assert negative.c_zero == Fraction(
        -139_346_856_249_159_510_592_887_403_067_604_231_006_636_548_576,
        15_778_903_924_631_944_373_755_373_772_525,
    )
    assert negative.c_stretching == Fraction(
        33_708_911_175_557_167_802_407_358_438_297_296,
        7_634_119_210_375_628_025,
    )
    assert negative.c_dissipation == Fraction(
        -29_539_076_408_838_097_505_959_388_392,
        415_990_095_881_741_039_835,
    )


def test_five_positive_stretching_witnesses_exclude_every_one_sided_weight() -> None:
    packets = {name: _packet(name) for name in ("a", "b", "c", "d", "e")}
    assert {
        name: (
            packet.norm,
            packet.stretching,
            packet.dissipation,
            packet.base_representatives,
            packet.directional_representatives,
            packet.derivative_support,
            packet.old_derivative_support,
            packet.restored_derivative_support,
        )
        for name, packet in packets.items()
    } == {
        "a": (Fraction(1250), Fraction(396), Fraction(4694), 22, 56, 110, 42, 68),
        "b": (Fraction(4740), Fraction(190), Fraction(22_540), 33, 93, 182, 62, 120),
        "c": (Fraction(304), Fraction(48), Fraction(476), 22, 54, 108, 44, 64),
        "d": (Fraction(11_726), Fraction(180), Fraction(57_066), 33, 96, 188, 62, 126),
        "e": (Fraction(526), Fraction(310), Fraction(922), 22, 54, 108, 44, 64),
    }
    assert _line(packets["a"]) == (
        Fraction(
            645_994_683_162_157_254_147_390_011_965_156_951,
            323_365_484_560_617_858_055_832_581_150_157_050,
        ),
        Fraction(3_736_844_280, 1_548_723_458_897),
        True,
    )
    assert _line(packets["b"]) == (
        Fraction(
            17_597_705_810_955_509_365_907_167_439_433_204_142_385,
            8_771_992_579_362_341_827_288_570_695_521_933_449_482,
        ),
        Fraction(-193_526_685, 4_154_290_377_181),
        False,
    )
    assert _line(packets["c"]) == (
        Fraction(
            2_061_026_195_292_102_968_900_474,
            1_009_857_414_805_578_169_355_341,
        ),
        Fraction(-328_320, 342_564_467),
        True,
    )
    assert _line(packets["d"]) == (
        Fraction(
            363_490_748_370_116_449_007_905_336_704_356_051_131_679,
            180_743_795_313_326_903_300_978_934_199_537_414_403_704,
        ),
        Fraction(-22_612_770, 239_468_405_017),
        False,
    )
    assert _line(packets["e"]) == (
        Fraction(
            50_375_044_749_914_577_217_529_551_933,
            36_254_645_323_574_826_514_060_776_419,
        ),
        Fraction(-189_557_250, 15_184_530_023),
        True,
    )

    a_intercept, a_slope, _ = _line(packets["a"])
    b_intercept, b_slope, _ = _line(packets["b"])
    c_intercept, c_slope, _ = _line(packets["c"])
    nonnegative_upper = (b_intercept - a_intercept) / (a_slope - b_slope)
    nonnegative_lower = (b_intercept - c_intercept) / (c_slope - b_slope)
    assert nonnegative_upper == Fraction(
        926_944_970_688_385_832_465_296_823_672_586_960_530_121_398_934_222_975_786_354_212_438_614_633_940_969,
        271_366_419_853_082_656_726_418_994_970_443_097_493_658_916_863_344_739_246_219_218_939_892_197_653_125,
    )
    assert nonnegative_lower == Fraction(
        20_427_391_710_480_004_766_000_173_026_468_650_808_980_480_158_129_952_027_228_571_073,
        535_486_823_821_604_292_367_817_693_436_341_083_313_485_508_729_349_264_355_093_650,
    )
    assert nonnegative_upper < nonnegative_lower

    d_intercept, d_slope, _ = _line(packets["d"])
    e_intercept, e_slope, _ = _line(packets["e"])
    nonpositive_lower = (a_intercept - d_intercept) / (d_slope - a_slope)
    nonpositive_upper = (e_intercept - d_intercept) / (d_slope - e_slope)
    assert nonpositive_lower == Fraction(
        512_645_923_960_555_708_114_188_911_715_301_425_545_194_339_243_058_537_823_005_471_203_730_946_527_153_923,
        96_210_141_341_592_853_445_927_765_342_384_811_223_790_913_457_393_894_746_343_687_671_676_333_636_830_000,
    )
    assert nonpositive_upper == Fraction(
        -350_185_488_064_366_856_316_865_288_735_578_800_046_226_221_405_984_380_932_458_854_394_072_107_549,
        6_979_517_969_174_365_059_645_916_216_880_305_736_150_720_174_299_550_602_919_115_332_365_478_240,
    )
    assert nonpositive_upper < nonpositive_lower


def test_all_packets_use_the_complete_directional_domain_and_direct_projector() -> None:
    for name in WITNESSES:
        shape = _build(name)
        packet = _packet(name)
        positive_support = tuple(mode for mode in shape if moving._is_representative(mode))
        assert integer_lattice_rank(positive_support) == 3
        assert packet.norm > 0
        assert packet.stretching > 0
        assert packet.dissipation > 0
        assert packet.gram_determinant_bar > 0
        assert packet.base_directions == 4 * packet.base_representatives
        assert packet.directional_directions == 4 * packet.directional_representatives
        assert packet.restored_derivative_support > 0
        assert packet.outside_directional_support == 0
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


def test_integer_dilation_preserves_brackets_and_gives_the_weight_law() -> None:
    shape = _build("positive_f")
    packet = _packet("positive_f")
    dilation = 3
    dilated_packet = _weighted_packet(moving._dilate(shape, dilation))
    assert dilated_packet.norm == packet.norm
    assert dilated_packet.stretching == packet.stretching
    assert dilated_packet.dissipation == dilation**2 * packet.dissipation
    assert dilated_packet.residual_norm_squared == packet.residual_norm_squared
    assert (
        dilated_packet.c_zero,
        dilated_packet.c_stretching,
        dilated_packet.c_dissipation,
    ) == (packet.c_zero, packet.c_stretching, packet.c_dissipation)

    normalized_stretching = Fraction(1, 216)
    normalized_dissipation = packet.dissipation / packet.norm
    dilated_dissipation = dilated_packet.dissipation / dilated_packet.norm
    for stretching_exponent, dissipation_exponent in ((0, -2), (2, 0), (3, 2)):
        bracket = (
            packet.c_zero
            + stretching_exponent * packet.c_stretching
            + dissipation_exponent * packet.c_dissipation
        )
        original_rate = (
            normalized_stretching**stretching_exponent
            * normalized_dissipation**dissipation_exponent
            * bracket
        )
        dilated_rate = (
            normalized_stretching**stretching_exponent
            * dilated_dissipation**dissipation_exponent
            * bracket
        )
        assert dilated_rate == Fraction(dilation) ** (2 * dissipation_exponent) * original_rate


def test_proof_records_the_exact_obstruction_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "C_0+pC_p+qC_q",
        "124021795513/87723866400>0",
        "800498865674245757518778733880153631",
        "q<=926944970688385832465296823672586960530121398934222975786354212438614633940969",
        "q>=20427391710480004766000173026468650808980480158129952027228571073",
        "q>=512645923960555708114188911715301425545194339243058537823005471203730946527153923",
        "q<=-350185488064366856316865288735578800046226221405984380932458854394072107549",
        "K+supp(V)",
        "no one-trajectory persistence theorem",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
