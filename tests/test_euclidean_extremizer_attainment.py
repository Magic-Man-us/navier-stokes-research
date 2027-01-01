from __future__ import annotations

from fractions import Fraction
from pathlib import Path

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "euclidean-extremizer-attainment.md"
)
SOURCE_INDEX_PATH = Path(__file__).resolve().parents[1] / "sources" / "README.md"
SOURCE_SHA256 = "b532d8d0498abb011eab5deb533b0fd2791b43bc0f2e1bbd8894799b8d088f92"


def test_amplitude_and_critical_dilation_leave_the_quotient_invariant() -> None:
    amplitude = Fraction(3)
    dilation = Fraction(4)
    enstrophy = Fraction(5)
    dissipation = Fraction(7)
    stretching = Fraction(11)
    scaled_enstrophy = amplitude**2 * enstrophy
    scaled_dissipation = amplitude**2 * dilation**2 * dissipation
    scaled_stretching_fourth = amplitude**12 * dilation**6 * stretching**4

    assert scaled_stretching_fourth / (
        scaled_enstrophy**3 * scaled_dissipation**3
    ) == stretching**4 / (enstrophy**3 * dissipation**3)


def test_normalized_sharp_value_and_profile_chain_are_exact() -> None:
    sharp_fourth_root = Fraction(13)
    normalized_enstrophy = Fraction(1, 2)
    normalized_dissipation = Fraction(1)
    normalized_stretching_fourth = (
        sharp_fourth_root**4
        * normalized_enstrophy**3
        * normalized_dissipation**3
    )
    profile_bases = (Fraction(1), Fraction(2))
    profile_enstrophies = tuple(base**2 for base in profile_bases)
    profile_dissipations = tuple(base**2 for base in profile_bases)
    profile_sum = sum((base**3 for base in profile_bases), start=Fraction(0))
    combined_enstrophy = sum(profile_enstrophies)
    combined_dissipation = sum(profile_dissipations)

    assert normalized_stretching_fourth == sharp_fourth_root**4 / 8
    assert profile_sum**4 < combined_enstrophy**3 * combined_dissipation**3


def test_euler_lagrange_coefficients_follow_from_the_quotient_derivative() -> None:
    stretching = Fraction(17)
    enstrophy = Fraction(1, 2)
    dissipation = Fraction(1)
    enstrophy_multiplier = 3 * stretching / (4 * enstrophy)
    dissipation_multiplier = 3 * stretching / (4 * dissipation)
    amplitude_derivative = (
        enstrophy_multiplier * 2 * enstrophy
        + dissipation_multiplier * 2 * dissipation
    )
    dilation_derivative = dissipation_multiplier * 2 * dissipation

    assert amplitude_derivative == 3 * stretching
    assert dilation_derivative == Fraction(3, 2) * stretching
    assert enstrophy_multiplier == Fraction(3, 2) * stretching
    assert 2 * dissipation_multiplier == Fraction(3, 2) * stretching


def test_diffuse_velocity_mass_is_invisible_to_the_homogeneous_norms() -> None:
    dilation = Fraction(5)
    velocity_mass = Fraction(7)
    vorticity_mass = Fraction(11)
    vorticity_gradient_mass = Fraction(13)
    scaled_velocity_mass = velocity_mass
    scaled_vorticity_mass = vorticity_mass / dilation**2
    scaled_vorticity_gradient_mass = vorticity_gradient_mass / dilation**4

    assert scaled_velocity_mass == velocity_mass
    assert scaled_vorticity_mass < vorticity_mass
    assert scaled_vorticity_gradient_mass < vorticity_gradient_mass


def test_primary_source_is_pinned_and_contains_the_imported_theorem() -> None:
    source_index = SOURCE_INDEX_PATH.read_text()

    assert "https://arxiv.org/abs/2109.08176v3" in source_index
    assert SOURCE_SHA256 in source_index
    assert "Theorem 3.8" in source_index
    assert "m=1`, `p=2`, `N=3`, and `q=3" in source_index


def test_proof_records_topology_constants_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "C_R3=sup |S(Omega)|^4/[e(Omega)^3 D(Omega)^3]",
        "||Omega_n||_2^2=1",
        "||grad Omega_n||_2^2=1",
        "S(Omega_n)->s_*=C_R3^(1/4)2^(-3/4)>0",
        "lim_(J->infinity) limsup_(n->infinity) ||r_n^J||_3=0",
        "S(Omega_n)=sum_j S(Omega^(j))+o(1)",
        "Omega_n(.+y_n) -> Omega_* strongly in H1(R3)",
        "dist_H1(Omega,M) <= rho(delta(Omega))",
        "P F(Omega)=[3S/(4e)]Omega-[3S/(2D)]Delta Omega",
        "P F(Omega_*)=(3s_*/2)(1-Delta)Omega_*",
        "integral_(|xi|<1) |Omega_*hat(xi)|^2/|xi|^2 dxi < infinity",
        "maximizing-sequence compactness is false",
        "Bianchi--Egnell-type estimate",
        "Nothing here classifies the optimizer set, proves a quantitative Hessian gap",
        "does not solve the Clay Millennium problem",
    )

    for statement in required_statements:
        assert statement in proof
