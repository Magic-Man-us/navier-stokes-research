from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "escape-time-parabolic-window-alignment.md"
)
SOURCE_INDEX_PATH = Path(__file__).resolve().parents[1] / "sources" / "README.md"

type SubcriticalNorm = Fraction
type UniversalConstant = Fraction
type Frequency = Fraction
type TimeInterval = Fraction
type ParabolicProduct = Fraction
type ReciprocalGap = int


def _upper_frequency(
    norm: SubcriticalNorm,
    cutoff_constant: UniversalConstant,
    reciprocal_gap: ReciprocalGap,
) -> Frequency:
    return cutoff_constant * norm**reciprocal_gap


def _local_lifespan(
    norm: SubcriticalNorm,
    lifespan_constant: UniversalConstant,
    reciprocal_gap: ReciprocalGap,
) -> TimeInterval:
    return (lifespan_constant / norm) ** (2 * reciprocal_gap)


def _window_product(
    norm: SubcriticalNorm,
    cutoff_constant: UniversalConstant,
    lifespan_constant: UniversalConstant,
    reciprocal_gap: ReciprocalGap,
) -> ParabolicProduct:
    frequency = _upper_frequency(norm, cutoff_constant, reciprocal_gap)
    half_lifespan = _local_lifespan(norm, lifespan_constant, reciprocal_gap) / 2
    return frequency**2 * half_lifespan


def _littlewood_paley_spectral_edge(nominal_frequency: Frequency) -> Frequency:
    ceiling_dyadic = Fraction(1)
    if nominal_frequency >= 1:
        while ceiling_dyadic < nominal_frequency:
            ceiling_dyadic *= 2
    else:
        while ceiling_dyadic / 2 >= nominal_frequency:
            ceiling_dyadic /= 2
    return ceiling_dyadic / 2


def test_subcritical_norm_cancels_from_the_parabolic_window() -> None:
    for reciprocal_gap in (2, 3, 4):
        cutoff_constant = Fraction(7, 3)
        lifespan_constant = Fraction(5, 4)
        expected = cutoff_constant**2 * lifespan_constant ** (2 * reciprocal_gap) / 2
        products = {
            _window_product(
                norm,
                cutoff_constant,
                lifespan_constant,
                reciprocal_gap,
            )
            for norm in (Fraction(2, 3), Fraction(5), Fraction(19, 7), Fraction(101))
        }
        assert products == {expected}


def test_one_eighth_is_a_rationally_certified_strict_heat_margin() -> None:
    parabolic_product = Fraction(1, 8)
    twice_product = 2 * parabolic_product
    exponential_series_lower_bound = 1 + twice_product

    assert exponential_series_lower_bound == Fraction(5, 4)
    assert exponential_series_lower_bound > Fraction(6, 5)


def test_larger_high_cutoff_constants_only_improve_the_heat_margin() -> None:
    norm = Fraction(13, 7)
    lifespan_constant = Fraction(2, 3)
    reciprocal_gap = 2
    products = tuple(
        _window_product(norm, cutoff, lifespan_constant, reciprocal_gap)
        for cutoff in (Fraction(1), Fraction(2), Fraction(5))
    )

    assert products[0] < products[1] < products[2]
    assert products[1] == 4 * products[0]
    assert products[2] == 25 * products[0]


def test_littlewood_paley_rounding_retains_the_conservative_half_frequency() -> None:
    for nominal_frequency in (
        Fraction(1, 3),
        Fraction(1),
        Fraction(7, 5),
        Fraction(2),
        Fraction(31, 4),
        Fraction(8),
        Fraction(17),
    ):
        spectral_edge = _littlewood_paley_spectral_edge(nominal_frequency)
        assert nominal_frequency / 2 <= spectral_edge < nominal_frequency
        assert spectral_edge**2 >= nominal_frequency**2 / 4


def test_proof_and_primary_source_index_record_the_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    source_index = SOURCE_INDEX_PATH.read_text()

    assert "frequency-resolved observability bridge" in proof
    assert "does not solve the Clay Millennium problem" in proof
    assert "1501.01043" in source_index
    assert "23643190036d0f98f8c0f9da5f506b138cf2363278b2a352537ba8c2b10184de" in (source_index)
